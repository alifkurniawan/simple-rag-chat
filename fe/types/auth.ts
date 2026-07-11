export type SessionUser = {
  name: string;
  email: string;
  photoURL: string | null;
};

export type StoredSession = {
  accessToken: string;
  expiresIn: number;
  user: SessionUser;
};

export type BackendLoginResponse = {
  access_token: string;
  token_type: string;
  expires_in: number;
};

export type VerifyTokenResponse = {
  uid: string;
  email: string;
  is_valid: boolean;
};
