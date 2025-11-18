/// Application constants
class AppConstants {
  // API Configuration
  static const String apiBaseUrl = 'https://your-backend-api.run.app';
  // For local development: 'http://10.0.2.2:8000' (Android emulator)
  // For local development: 'http://localhost:8000' (iOS simulator)

  // API Endpoints
  static const String authRegisterEndpoint = '/auth/register';
  static const String authTokenEndpoint = '/auth/token';
  static const String usersMeEndpoint = '/users/me';
  static const String jobsFeedEndpoint = '/jobs/feed';
  static const String jobsSwipeEndpoint = '/jobs/swipe';
  static const String jobsLikedEndpoint = '/jobs/liked';
  static const String cvUploadBaseEndpoint = '/cv/upload-base';
  static const String cvCustomizeEndpoint = '/cv/customize';
  static const String cvGeneratedEndpoint = '/cv/generated';

  // Storage Keys
  static const String tokenStorageKey = 'auth_token';
  static const String userIdStorageKey = 'user_id';

  // UI Configuration
  static const int jobFeedLimit = 10;
  static const double cardPadding = 16.0;
  static const double cardBorderRadius = 20.0;

  // Animation Durations
  static const Duration swipeAnimationDuration = Duration(milliseconds: 300);
  static const Duration toastDuration = Duration(seconds: 2);
}

/// App theme colors
class AppColors {
  static const primaryColor = 0xFF6C63FF;
  static const accentColor = 0xFFFF6584;
  static const backgroundColor = 0xFFF8F9FA;
  static const cardColor = 0xFFFFFFFF;
  static const textPrimaryColor = 0xFF2C3E50;
  static const textSecondaryColor = 0xFF7F8C8D;
  static const successColor = 0xFF2ECC71;
  static const errorColor = 0xFFE74C3C;
  static const likeColor = 0xFF2ECC71;
  static const passColor = 0xFFE74C3C;
}

/// App text styles
class AppTextStyles {
  static const titleLarge = 24.0;
  static const titleMedium = 20.0;
  static const bodyLarge = 16.0;
  static const bodyMedium = 14.0;
  static const bodySmall = 12.0;
}
