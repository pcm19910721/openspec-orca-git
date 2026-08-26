/**
 * Shared API contracts.
 *
 * Contract files are read-only during ordinary implementation tasks.
 * Change them only through a dedicated contract-change Task Spec.
 */

export interface ApiError {
  code: string;
  message: string;
  details?: Readonly<Record<string, unknown>>;
}

export interface ApiSuccess<T> {
  success: true;
  data: T;
  error?: never;
  requestId: string;
  timestamp: string;
}

export interface ApiFailure {
  success: false;
  data?: never;
  error: ApiError;
  requestId: string;
  timestamp: string;
}

export type ApiResponse<T> = ApiSuccess<T> | ApiFailure;

// Business contract example: query a user profile without leaking storage models.
export type UserId = string & { readonly __brand: "UserId" };

export interface UserProfile {
  id: UserId;
  displayName: string;
  email: string;
  status: "active" | "disabled";
}

export interface GetUserRequest {
  userId: UserId;
}

export type GetUserResponse = ApiResponse<UserProfile>;
