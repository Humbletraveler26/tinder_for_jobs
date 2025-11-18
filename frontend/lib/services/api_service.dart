import 'package:dio/dio.dart';
import 'package:tinder_for_jobs/core/constants.dart';
import 'package:tinder_for_jobs/models/user.dart';
import 'package:tinder_for_jobs/models/job.dart';
import 'package:tinder_for_jobs/models/generated_cv.dart';
import 'package:tinder_for_jobs/services/storage_service.dart';

/// API service for backend communication
class ApiService {
  late final Dio _dio;
  final StorageService _storageService;

  ApiService(this._storageService) {
    _dio = Dio(BaseOptions(
      baseUrl: AppConstants.apiBaseUrl,
      connectTimeout: const Duration(seconds: 30),
      receiveTimeout: const Duration(seconds: 30),
      headers: {
        'Content-Type': 'application/json',
      },
    ));

    // Add token interceptor
    _dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) async {
          final token = await _storageService.getToken();
          if (token != null) {
            options.headers['Authorization'] = 'Bearer $token';
          }
          return handler.next(options);
        },
        onError: (error, handler) async {
          // Handle 401 Unauthorized - token expired
          if (error.response?.statusCode == 401) {
            await _storageService.deleteToken();
          }
          return handler.next(error);
        },
      ),
    );
  }

  /// Register a new user
  Future<User> register(String email, String password) async {
    try {
      final response = await _dio.post(
        AppConstants.authRegisterEndpoint,
        data: {
          'email': email,
          'password': password,
        },
      );
      return User.fromJson(response.data);
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Login and get token
  Future<String> login(String email, String password) async {
    try {
      final response = await _dio.post(
        AppConstants.authTokenEndpoint,
        data: {
          'username': email, // OAuth2 uses 'username'
          'password': password,
        },
        options: Options(
          contentType: Headers.formUrlEncodedContentType,
        ),
      );

      final token = response.data['access_token'];
      await _storageService.saveToken(token);
      return token;
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Get current user info
  Future<User> getCurrentUser() async {
    try {
      final response = await _dio.get(AppConstants.usersMeEndpoint);
      return User.fromJson(response.data);
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Upload base CV
  Future<void> uploadBaseCV(String filePath) async {
    try {
      final formData = FormData.fromMap({
        'file': await MultipartFile.fromFile(filePath),
      });

      await _dio.post(
        AppConstants.cvUploadBaseEndpoint,
        data: formData,
      );
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Get job feed
  Future<List<Job>> getJobFeed({int limit = 10, int skip = 0}) async {
    try {
      final response = await _dio.get(
        AppConstants.jobsFeedEndpoint,
        queryParameters: {
          'limit': limit,
          'skip': skip,
        },
      );

      final feedResponse = JobFeedResponse.fromJson(response.data);
      return feedResponse.jobs;
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Swipe on a job
  Future<void> swipeJob(int jobId, bool didLike) async {
    try {
      await _dio.post(
        AppConstants.jobsSwipeEndpoint,
        data: {
          'job_id': jobId,
          'did_like': didLike,
        },
      );
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Get liked jobs
  Future<List<Job>> getLikedJobs() async {
    try {
      final response = await _dio.get(AppConstants.jobsLikedEndpoint);
      return (response.data as List).map((j) => Job.fromJson(j)).toList();
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Request CV generation for a job
  Future<Map<String, dynamic>> requestCVGeneration(int jobId) async {
    try {
      final response = await _dio.post(
        '${AppConstants.cvCustomizeEndpoint}/$jobId',
      );
      return response.data;
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Get generated CVs
  Future<List<GeneratedCV>> getGeneratedCVs() async {
    try {
      final response = await _dio.get(AppConstants.cvGeneratedEndpoint);
      return (response.data as List)
          .map((cv) => GeneratedCV.fromJson(cv))
          .toList();
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Get download URL for a generated CV
  Future<String> getCVDownloadUrl(int cvId) async {
    try {
      final response = await _dio.get('/cv/download/$cvId');
      return response.data['download_url'];
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Logout
  Future<void> logout() async {
    await _storageService.deleteToken();
  }

  /// Handle Dio errors
  String _handleError(DioException error) {
    if (error.response != null) {
      final statusCode = error.response!.statusCode;
      final data = error.response!.data;

      if (data is Map && data.containsKey('detail')) {
        return data['detail'].toString();
      }

      switch (statusCode) {
        case 400:
          return 'Invalid request. Please check your input.';
        case 401:
          return 'Unauthorized. Please login again.';
        case 403:
          return 'Access forbidden.';
        case 404:
          return 'Resource not found.';
        case 500:
          return 'Server error. Please try again later.';
        default:
          return 'An error occurred. Please try again.';
      }
    } else if (error.type == DioExceptionType.connectionTimeout ||
        error.type == DioExceptionType.receiveTimeout) {
      return 'Connection timeout. Please check your internet.';
    } else if (error.type == DioExceptionType.connectionError) {
      return 'No internet connection.';
    }

    return 'An unexpected error occurred.';
  }
}
