import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:tinder_for_jobs/services/storage_service.dart';
import 'package:tinder_for_jobs/services/api_service.dart';
import 'package:tinder_for_jobs/models/user.dart';
import 'package:tinder_for_jobs/models/job.dart';
import 'package:tinder_for_jobs/models/generated_cv.dart';

/// Storage service provider
final storageServiceProvider = Provider<StorageService>((ref) {
  return StorageService();
});

/// API service provider
final apiServiceProvider = Provider<ApiService>((ref) {
  final storageService = ref.watch(storageServiceProvider);
  return ApiService(storageService);
});

/// Authentication state provider
final authStateProvider = FutureProvider<bool>((ref) async {
  final storageService = ref.watch(storageServiceProvider);
  return await storageService.isAuthenticated();
});

/// Current user provider
final currentUserProvider = FutureProvider<User?>((ref) async {
  final apiService = ref.watch(apiServiceProvider);
  final isAuth = await ref.watch(authStateProvider.future);

  if (!isAuth) return null;

  try {
    return await apiService.getCurrentUser();
  } catch (e) {
    return null;
  }
});

/// Job feed provider
final jobFeedProvider = FutureProvider<List<Job>>((ref) async {
  final apiService = ref.watch(apiServiceProvider);
  return await apiService.getJobFeed(limit: 10);
});

/// Liked jobs provider
final likedJobsProvider = FutureProvider<List<Job>>((ref) async {
  final apiService = ref.watch(apiServiceProvider);
  return await apiService.getLikedJobs();
});

/// Generated CVs provider
final generatedCVsProvider = FutureProvider<List<GeneratedCV>>((ref) async {
  final apiService = ref.watch(apiServiceProvider);
  return await apiService.getGeneratedCVs();
});

/// Swipe state notifier
class SwipeNotifier extends StateNotifier<AsyncValue<void>> {
  final ApiService apiService;

  SwipeNotifier(this.apiService) : super(const AsyncValue.data(null));

  Future<void> swipe(int jobId, bool didLike) async {
    state = const AsyncValue.loading();
    try {
      await apiService.swipeJob(jobId, didLike);
      state = const AsyncValue.data(null);
    } catch (e, stack) {
      state = AsyncValue.error(e, stack);
    }
  }
}

final swipeNotifierProvider =
    StateNotifierProvider<SwipeNotifier, AsyncValue<void>>((ref) {
  final apiService = ref.watch(apiServiceProvider);
  return SwipeNotifier(apiService);
});
