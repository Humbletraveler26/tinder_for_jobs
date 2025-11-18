## Tinder for Jobs - Flutter Frontend

Mobile application (iOS & Android) for the Tinder for Jobs platform. Features Tinder-like job swiping and AI-powered CV customization.

## Features

- **Tinder-Style Swiping**: Intuitive job discovery
- **User Authentication**: JWT-based secure authentication
- **Job Feed**: Browse jobs you haven't seen yet
- **CV Upload**: Upload your base CV
- **AI CV Generation**: Generate customized CVs for jobs you like
- **CV Management**: View and download generated CVs

## Technology Stack

- **Flutter 3.0+**
- **Dart 3.0+**
- **Riverpod** - State management
- **Dio** - HTTP client
- **flutter_secure_storage** - Secure token storage
- **flutter_card_swiper** - Swipe functionality

## Project Structure

```
frontend/
├── lib/
│   ├── core/
│   │   └── constants.dart          # App constants
│   ├── features/
│   │   ├── auth/
│   │   │   └── login_screen.dart   # Login/Register screen
│   │   ├── swiper/
│   │   │   └── job_swipe_screen.dart  # Main swipe screen
│   │   └── cv_list/                # CV list (to be implemented)
│   ├── models/
│   │   ├── user.dart               # User model
│   │   ├── job.dart                # Job model
│   │   └── generated_cv.dart       # Generated CV model
│   ├── providers/
│   │   └── providers.dart          # Riverpod providers
│   ├── services/
│   │   ├── api_service.dart        # API client
│   │   └── storage_service.dart    # Secure storage
│   ├── widgets/
│   │   └── job_card.dart           # Job card widget
│   └── main.dart                   # App entry point
├── pubspec.yaml
└── README.md
```

## Setup Instructions

### Prerequisites

- Flutter SDK 3.0+
- Dart 3.0+
- Android Studio / Xcode (for simulators)
- VS Code or Android Studio with Flutter plugin

### Installation

1. **Install Flutter dependencies:**
```bash
cd frontend
flutter pub get
```

2. **Configure API endpoint:**

Edit `lib/core/constants.dart`:
```dart
static const String apiBaseUrl = 'https://your-backend-api.run.app';
```

For local development:
- Android Emulator: `http://10.0.2.2:8000`
- iOS Simulator: `http://localhost:8000`

3. **Run the app:**
```bash
# List available devices
flutter devices

# Run on specific device
flutter run -d <device_id>

# Run in debug mode
flutter run

# Run in release mode
flutter run --release
```

## Key Components

### API Service

Located in `lib/services/api_service.dart`:

```dart
final apiService = ref.read(apiServiceProvider);

// Login
await apiService.login(email, password);

// Get jobs
final jobs = await apiService.getJobFeed();

// Swipe
await apiService.swipeJob(jobId, didLike: true);

// Generate CV
await apiService.requestCVGeneration(jobId);
```

### State Management

Using Riverpod providers in `lib/providers/providers.dart`:

```dart
// Watch authentication state
final authState = ref.watch(authStateProvider);

// Watch job feed
final jobs = ref.watch(jobFeedProvider);

// Watch current user
final user = ref.watch(currentUserProvider);
```

### Job Swiper

The main screen uses `flutter_card_swiper` package:

- Swipe right = Like job (triggers CV generation option)
- Swipe left = Pass on job
- Buttons for manual swiping

## Authentication Flow

1. User enters email/password
2. App calls `/auth/token` endpoint
3. JWT token is stored securely using `flutter_secure_storage`
4. Token is automatically added to all API requests via Dio interceptor
5. On 401 response, token is cleared and user is logged out

## CV Generation Flow

1. User swipes right on a job
2. Dialog prompts to generate customized CV
3. If confirmed, calls `/cv/customize/{job_id}`
4. Backend calls AI service to generate CV
5. Generated CV is saved and can be viewed in CV list

## Building for Production

### Android

```bash
# Build APK
flutter build apk --release

# Build App Bundle (for Google Play)
flutter build appbundle --release
```

Output: `build/app/outputs/flutter-apk/app-release.apk`

### iOS

```bash
# Build iOS app
flutter build ios --release
```

Then open in Xcode for signing and distribution.

## Environment Configuration

### Development
- API: Local backend or development server
- Debug mode enabled
- Hot reload available

### Production
- API: Production Cloud Run URLs
- Release mode
- Obfuscated code
- Optimized

## Features to Implement

### Currently Working
- ✅ User authentication
- ✅ Job feed and swiping
- ✅ CV upload
- ✅ CV generation request

### To Be Implemented
- [ ] Liked jobs screen
- [ ] Generated CVs list screen
- [ ] CV preview/download
- [ ] User profile screen
- [ ] Settings screen
- [ ] Push notifications
- [ ] Offline support
- [ ] Dark mode

## Screens Overview

### 1. Login Screen (`login_screen.dart`)
- Email/password input
- Login/Register toggle
- Form validation
- Error handling

### 2. Job Swipe Screen (`job_swipe_screen.dart`)
- Card swiper with job cards
- Like/Pass buttons
- CV generation dialog
- Progress indicator
- Auto-load more jobs

### 3. Job Card Widget (`job_card.dart`)
- Company name
- Job title
- Location
- Description
- Posted date

## Testing

### Run tests
```bash
flutter test
```

### Integration tests
```bash
flutter test integration_test
```

## Debugging

### Enable Flutter DevTools
```bash
flutter pub global activate devtools
flutter pub global run devtools
```

### View logs
```bash
flutter logs
```

### Debug API calls

The `ApiService` logs all requests and responses in debug mode.

## Common Issues

### "Connection refused" error
- Check API endpoint URL
- For Android emulator, use `10.0.2.2` instead of `localhost`
- Ensure backend is running

### "Certificate verification failed"
- For development with self-signed certificates, you may need to disable SSL verification (development only!)

### "Token expired"
- The app automatically handles 401 responses
- User will be redirected to login screen

## Performance Optimization

- Images are not cached (implement if needed)
- API responses are not cached (implement if needed)
- Use `const` constructors where possible
- Lazy loading for job feed

## Dependencies

Key packages used:

```yaml
flutter_riverpod: ^2.4.9      # State management
dio: ^5.4.0                   # HTTP client
flutter_secure_storage: ^9.0.0 # Secure storage
flutter_card_swiper: ^6.0.0   # Card swiping
file_picker: ^6.1.1           # File selection
fluttertoast: ^8.2.4          # Toast messages
```

## API Endpoints Used

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/auth/register` | POST | Register new user |
| `/auth/token` | POST | Login and get JWT |
| `/users/me` | GET | Get current user |
| `/jobs/feed` | GET | Get job feed |
| `/jobs/swipe` | POST | Record swipe |
| `/jobs/liked` | GET | Get liked jobs |
| `/cv/upload-base` | POST | Upload base CV |
| `/cv/customize/{id}` | POST | Generate custom CV |
| `/cv/generated` | GET | List generated CVs |

## Contributing

1. Create a new branch
2. Make changes
3. Test thoroughly
4. Submit PR

## License

MIT
