import unittest

from tests.test_supervised_execution_contract import execution


class WriteScopeAnalysisTests(unittest.TestCase):
    def test_disjoint_scopes_can_run_in_parallel(self):
        result = execution.analyze_write_scope_overlap(
            execution.TaskWriteScope("a", ("tools/a",)),
            execution.TaskWriteScope("b", ("tools/b",)),
        )
        self.assertEqual(execution.ParallelDecision.PARALLEL, result.decision)
        self.assertEqual((), result.paths)

    def test_parent_child_paths_conflict(self):
        result = execution.analyze_write_scope_overlap(
            execution.TaskWriteScope("a", ("tools",)),
            execution.TaskWriteScope("b", ("tools/supervised_execution",)),
        )
        self.assertEqual(execution.ParallelDecision.CONFLICT, result.decision)
        self.assertEqual(("tools/supervised_execution",), result.paths)

    def test_denied_path_takes_priority_over_allowed_overlap(self):
        result = execution.analyze_write_scope_overlap(
            execution.TaskWriteScope("a", ("tools",), ("tools/generated",)),
            execution.TaskWriteScope("b", ("tools/generated",)),
        )
        self.assertEqual(execution.ParallelDecision.PARALLEL, result.decision)

    def test_dependency_serializes_overlapping_scopes(self):
        result = execution.analyze_write_scope_overlap(
            execution.TaskWriteScope("a", ("tools",), depends_on=("b",)),
            execution.TaskWriteScope("b", ("tools/supervised_execution",)),
        )
        self.assertEqual(execution.ParallelDecision.SERIALIZED, result.decision)


class ScopeLockTests(unittest.TestCase):
    def lock(self, **changes):
        values = {
            "workspace_id": "project-root",
            "workspace_root_ref": "workspace-snapshot-1",
            "contract_revision": 1,
            "allowed_paths": ("tools/supervised_execution",),
            "denied_paths": ("tools/supervised_execution/secret",),
            "allowed_operations": tuple(execution.Operation),
            "protected_paths": (),
            "authorized_protected_paths": (),
        }
        values.update(changes)
        return execution.ScopeLock(**values)

    def resolved(self, path):
        return execution.ResolvedPath(path, path, True)

    def test_each_declared_operation_is_evaluated_separately(self):
        for operation in execution.Operation:
            with self.subTest(operation=operation):
                lock = self.lock(allowed_operations=(operation,))
                target = self.resolved("tools/supervised_execution/item")
                destination = self.resolved("tools/supervised_execution/moved")
                result = execution.authorize_operation(
                    lock,
                    operation,
                    target,
                    destination=destination if operation is execution.Operation.MOVE else None,
                )
                self.assertTrue(result.allowed)

        denied = execution.authorize_operation(
            self.lock(allowed_operations=(execution.Operation.READ,)),
            execution.Operation.WRITE,
            self.resolved("tools/supervised_execution/item"),
        )
        self.assertEqual("operation_not_allowed", denied.code)

    def test_absolute_parent_and_unannounced_paths_are_denied(self):
        cases = (
            (execution.ResolvedPath("C:/outside", None, False), "invalid_requested_path"),
            (execution.ResolvedPath("../outside", None, False), "invalid_requested_path"),
            (self.resolved("docs/README.md"), "path_not_allowed"),
        )
        for target, code in cases:
            with self.subTest(code=code):
                result = execution.authorize_operation(self.lock(), execution.Operation.WRITE, target)
                self.assertFalse(result.allowed)
                self.assertEqual(code, result.code)

    def test_final_symlink_target_outside_workspace_is_denied(self):
        target = execution.ResolvedPath(
            "tools/supervised_execution/link", None, False
        )
        result = execution.authorize_operation(self.lock(), execution.Operation.WRITE, target)
        self.assertEqual("final_path_outside_workspace", result.code)

    def test_denied_path_wins_inside_allowed_path(self):
        result = execution.authorize_operation(
            self.lock(), execution.Operation.READ, self.resolved("tools/supervised_execution/secret/x")
        )
        self.assertEqual("path_denied", result.code)

    def test_destructive_source_cannot_contain_a_denied_subtree(self):
        root = self.resolved("tools/supervised_execution")
        destination = self.resolved("tools/supervised_execution/moved")
        for operation in (execution.Operation.DELETE, execution.Operation.MOVE):
            with self.subTest(operation=operation):
                result = execution.authorize_operation(
                    self.lock(),
                    operation,
                    root,
                    destination=destination if operation is execution.Operation.MOVE else None,
                )
                self.assertFalse(result.allowed)
                self.assertEqual("denied_subtree_affected", result.code)
                self.assertEqual(("tools/supervised_execution/secret",), result.paths)

        # MOVE 的目标只是落点，目标目录包含拒绝子树不会连带修改该子树。
        allowed = execution.authorize_operation(
            self.lock(),
            execution.Operation.MOVE,
            self.resolved("tools/supervised_execution/item"),
            destination=root,
        )
        self.assertTrue(allowed.allowed)

    def test_protected_baseline_is_preserved_without_explicit_authorization(self):
        lock = self.lock(protected_paths=("tools/supervised_execution/existing.py",))
        target = self.resolved("tools/supervised_execution/existing.py")
        denied = execution.authorize_operation(lock, execution.Operation.WRITE, target)
        self.assertEqual("protected_baseline", denied.code)
        self.assertEqual(("tools/supervised_execution/existing.py",), denied.paths)

        authorized = self.lock(
            protected_paths=("tools/supervised_execution/existing.py",),
            authorized_protected_paths=("tools/supervised_execution/existing.py",),
        )
        self.assertTrue(
            execution.authorize_operation(authorized, execution.Operation.WRITE, target).allowed
        )

    def test_scope_expansion_requires_coordinator_and_higher_revision(self):
        current = self.lock()
        in_place = self.lock(allowed_paths=("tools",))
        self.assertEqual(
            "higher_revision_required",
            execution.authorize_scope_expansion(
                current, in_place, coordinator_authorized=True
            ).code,
        )

        higher = self.lock(contract_revision=2, allowed_paths=("tools",))
        self.assertEqual(
            "coordinator_authorization_required",
            execution.authorize_scope_expansion(
                current, higher, coordinator_authorized=False
            ).code,
        )
        self.assertTrue(
            execution.authorize_scope_expansion(
                current, higher, coordinator_authorized=True
            ).allowed
        )


if __name__ == "__main__":
    unittest.main()
