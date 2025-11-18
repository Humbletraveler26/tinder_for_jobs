import 'package:flutter/material.dart';
import 'package:tinder_for_jobs/models/job.dart';
import 'package:tinder_for_jobs/core/constants.dart';

class JobCard extends StatelessWidget {
  final Job job;

  const JobCard({super.key, required this.job});

  @override
  Widget build(BuildContext context) {
    return Card(
      elevation: 8,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(AppConstants.cardBorderRadius),
      ),
      child: Container(
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(AppConstants.cardBorderRadius),
          gradient: const LinearGradient(
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
            colors: [
              Color(AppColors.cardColor),
              Color(0xFFF5F7FA),
            ],
          ),
        ),
        child: Padding(
          padding: const EdgeInsets.all(24.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Company name
              Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 12,
                  vertical: 6,
                ),
                decoration: BoxDecoration(
                  color: const Color(AppColors.primaryColor).withOpacity(0.1),
                  borderRadius: BorderRadius.circular(20),
                ),
                child: Text(
                  job.companyName,
                  style: const TextStyle(
                    fontSize: AppTextStyles.bodySmall,
                    color: Color(AppColors.primaryColor),
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ),
              const SizedBox(height: 16),

              // Job title
              Text(
                job.title,
                style: const TextStyle(
                  fontSize: AppTextStyles.titleMedium,
                  fontWeight: FontWeight.bold,
                  color: Color(AppColors.textPrimaryColor),
                ),
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
              ),
              const SizedBox(height: 8),

              // Location
              Row(
                children: [
                  const Icon(
                    Icons.location_on_outlined,
                    size: 16,
                    color: Color(AppColors.textSecondaryColor),
                  ),
                  const SizedBox(width: 4),
                  Text(
                    job.locationDisplay,
                    style: const TextStyle(
                      fontSize: AppTextStyles.bodySmall,
                      color: Color(AppColors.textSecondaryColor),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 16),

              const Divider(),
              const SizedBox(height: 16),

              // Description
              Expanded(
                child: SingleChildScrollView(
                  child: Text(
                    job.description,
                    style: const TextStyle(
                      fontSize: AppTextStyles.bodyMedium,
                      color: Color(AppColors.textPrimaryColor),
                      height: 1.5,
                    ),
                  ),
                ),
              ),

              const SizedBox(height: 16),

              // Footer info
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Text(
                    'Posted ${_formatDate(job.scrapedAt)}',
                    style: const TextStyle(
                      fontSize: AppTextStyles.bodySmall,
                      color: Color(AppColors.textSecondaryColor),
                      fontStyle: FontStyle.italic,
                    ),
                  ),
                  Icon(
                    Icons.arrow_forward,
                    color: const Color(AppColors.textSecondaryColor),
                    size: 20,
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }

  String _formatDate(DateTime date) {
    final now = DateTime.now();
    final difference = now.difference(date);

    if (difference.inDays == 0) {
      return 'today';
    } else if (difference.inDays == 1) {
      return 'yesterday';
    } else if (difference.inDays < 7) {
      return '${difference.inDays} days ago';
    } else if (difference.inDays < 30) {
      final weeks = (difference.inDays / 7).floor();
      return '$weeks ${weeks == 1 ? 'week' : 'weeks'} ago';
    } else {
      final months = (difference.inDays / 30).floor();
      return '$months ${months == 1 ? 'month' : 'months'} ago';
    }
  }
}
