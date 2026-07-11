# Frontend Simple Chat RAG

This frontend is built with the Next.js App Router and provides:

- a `login` page
- a protected `index` page
- Google sign-in using Firebase Authentication
- a header with the user's name and photo
- a sidebar with a prompt, file upload, and logout
- a chat room placeholder for future development

## Running the Project

1. Copy the env file:

```bash
cp .env.local.example .env.local
```

2. Fill in the Firebase configuration in `.env.local`

3. Run the frontend:

```bash
npm install
npm run dev
```

4. Open [http://localhost:3000](http://localhost:3000)

## Environment Variable

```env
NEXT_PUBLIC_FIREBASE_API_KEY=
NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN=
NEXT_PUBLIC_FIREBASE_PROJECT_ID=
NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET=
NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID=
NEXT_PUBLIC_FIREBASE_APP_ID=
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

## Notes

- Make sure Google Sign-In is enabled in Firebase Console.
- Make sure the backend API is running at `http://localhost:8000`.
- The backend is already set up to receive the Firebase ID token at `POST /auth/login`.
