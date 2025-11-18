import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:tinder_for_jobs/core/constants.dart';

/// Secure storage service for tokens and sensitive data
class StorageService {
  static const _storage = FlutterSecureStorage();

  /// Save authentication token
  Future<void> saveToken(String token) async {
    await _storage.write(key: AppConstants.tokenStorageKey, value: token);
  }

  /// Get authentication token
  Future<String?> getToken() async {
    return await _storage.read(key: AppConstants.tokenStorageKey);
  }

  /// Delete authentication token
  Future<void> deleteToken() async {
    await _storage.delete(key: AppConstants.tokenStorageKey);
  }

  /// Check if user is authenticated
  Future<bool> isAuthenticated() async {
    final token = await getToken();
    return token != null && token.isNotEmpty;
  }

  /// Clear all storage
  Future<void> clearAll() async {
    await _storage.deleteAll();
  }
}
