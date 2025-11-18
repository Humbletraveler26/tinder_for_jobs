import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_card_swiper/flutter_card_swiper.dart';
import 'package:tinder_for_jobs/providers/providers.dart';
import 'package:tinder_for_jobs/models/job.dart';
import 'package:tinder_for_jobs/core/constants.dart';
import 'package:tinder_for_jobs/widgets/job_card.dart';
import 'package:fluttertoast/fluttertoast.dart';

class JobSwipeScreen extends ConsumerStatefulWidget {
  const JobSwipeScreen({super.key});

  @override
  ConsumerState<JobSwipeScreen> createState() => _JobSwipeScreenState();
}

class _JobSwipeScreenState extends ConsumerState<JobSwipeScreen> {
  final CardSwiperController _controller = CardSwiperController();
  List<Job> _jobs = [];
  int _currentIndex = 0;

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  Future<void> _handleSwipe(int index, CardSwiperDirection direction) async {
    if (index >= _jobs.length) return;

    final job = _jobs[index];
    final didLike = direction == CardSwiperDirection.right;

    try {
      final apiService = ref.read(apiServiceProvider);
      await apiService.swipeJob(job.id, didLike);

      if (didLike) {
        // Show CV generation option
        if (mounted) {
          _showCVGenerationDialog(job);
        }
      }

      setState(() => _currentIndex = index + 1);

      // Load more jobs if running low
      if (_currentIndex >= _jobs.length - 2) {
        _loadMoreJobs();
      }
    } catch (e) {
      Fluttertoast.showToast(
        msg: 'Error: $e',
        backgroundColor: const Color(AppColors.errorColor),
      );
    }
  }

  Future<void> _loadMoreJobs() async {
    try {
      final apiService = ref.read(apiServiceProvider);
      final newJobs = await apiService.getJobFeed(
        limit: 10,
        skip: _jobs.length,
      );

      if (mounted && newJobs.isNotEmpty) {
        setState(() => _jobs.addAll(newJobs));
      }
    } catch (e) {
      // Silently fail for background loading
    }
  }

  void _showCVGenerationDialog(Job job) {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Generate Custom CV?'),
        content: Text(
          'Would you like to generate a customized CV for this position at ${job.companyName}?',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Later'),
          ),
          ElevatedButton(
            onPressed: () {
              Navigator.pop(context);
              _generateCV(job);
            },
            style: ElevatedButton.styleFrom(
              backgroundColor: const Color(AppColors.primaryColor),
            ),
            child: const Text('Generate'),
          ),
        ],
      ),
    );
  }

  Future<void> _generateCV(Job job) async {
    // Show loading dialog
    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (context) => const AlertDialog(
        content: Row(
          children: [
            CircularProgressIndicator(),
            SizedBox(width: 20),
            Text('Generating your CV...'),
          ],
        ),
      ),
    );

    try {
      final apiService = ref.read(apiServiceProvider);
      await apiService.requestCVGeneration(job.id);

      if (mounted) {
        Navigator.pop(context); // Close loading dialog

        Fluttertoast.showToast(
          msg: 'CV generated successfully!',
          backgroundColor: const Color(AppColors.successColor),
        );

        // Refresh generated CVs list
        ref.invalidate(generatedCVsProvider);
      }
    } catch (e) {
      if (mounted) {
        Navigator.pop(context); // Close loading dialog

        showDialog(
          context: context,
          builder: (context) => AlertDialog(
            title: const Text('Error'),
            content: Text(e.toString()),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(context),
                child: const Text('OK'),
              ),
            ],
          ),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final jobFeedAsync = ref.watch(jobFeedProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Find Jobs'),
        backgroundColor: const Color(AppColors.primaryColor),
        foregroundColor: Colors.white,
        actions: [
          IconButton(
            icon: const Icon(Icons.favorite),
            onPressed: () => Navigator.pushNamed(context, '/liked'),
          ),
          IconButton(
            icon: const Icon(Icons.description),
            onPressed: () => Navigator.pushNamed(context, '/cvs'),
          ),
        ],
      ),
      body: jobFeedAsync.when(
        data: (jobs) {
          if (_jobs.isEmpty) {
            _jobs = jobs;
          }

          if (_jobs.isEmpty) {
            return Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  const Icon(
                    Icons.work_off,
                    size: 80,
                    color: Color(AppColors.textSecondaryColor),
                  ),
                  const SizedBox(height: 16),
                  Text(
                    'No jobs available',
                    style: TextStyle(
                      fontSize: AppTextStyles.bodyLarge,
                      color: const Color(AppColors.textSecondaryColor),
                    ),
                  ),
                ],
              ),
            );
          }

          return Column(
            children: [
              // Progress indicator
              Padding(
                padding: const EdgeInsets.all(16.0),
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Text(
                      '${_currentIndex + 1} / ${_jobs.length}',
                      style: const TextStyle(
                        fontSize: AppTextStyles.bodyMedium,
                        color: Color(AppColors.textSecondaryColor),
                      ),
                    ),
                  ],
                ),
              ),

              // Card swiper
              Expanded(
                child: CardSwiper(
                  controller: _controller,
                  cardsCount: _jobs.length,
                  onSwipe: _handleSwipe,
                  cardBuilder: (context, index, percentThresholdX, percentThresholdY) {
                    return JobCard(job: _jobs[index]);
                  },
                  padding: const EdgeInsets.all(AppConstants.cardPadding),
                ),
              ),

              // Action buttons
              Padding(
                padding: const EdgeInsets.all(24.0),
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                  children: [
                    // Pass button
                    FloatingActionButton(
                      heroTag: 'pass',
                      onPressed: () => _controller.swipe(CardSwiperDirection.left),
                      backgroundColor: const Color(AppColors.passColor),
                      child: const Icon(Icons.close, size: 32),
                    ),

                    // Like button
                    FloatingActionButton(
                      heroTag: 'like',
                      onPressed: () => _controller.swipe(CardSwiperDirection.right),
                      backgroundColor: const Color(AppColors.likeColor),
                      child: const Icon(Icons.favorite, size: 32),
                    ),
                  ],
                ),
              ),
            ],
          );
        },
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (error, stack) => Center(
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const Icon(
                Icons.error_outline,
                size: 80,
                color: Color(AppColors.errorColor),
              ),
              const SizedBox(height: 16),
              Text(
                'Error: $error',
                textAlign: TextAlign.center,
                style: const TextStyle(color: Color(AppColors.errorColor)),
              ),
              const SizedBox(height: 16),
              ElevatedButton(
                onPressed: () => ref.invalidate(jobFeedProvider),
                child: const Text('Retry'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
