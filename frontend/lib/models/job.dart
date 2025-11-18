/// Job model
class Job {
  final int id;
  final String title;
  final String description;
  final String companyName;
  final String? location;
  final String originalUrl;
  final DateTime scrapedAt;

  Job({
    required this.id,
    required this.title,
    required this.description,
    required this.companyName,
    this.location,
    required this.originalUrl,
    required this.scrapedAt,
  });

  factory Job.fromJson(Map<String, dynamic> json) {
    return Job(
      id: json['id'],
      title: json['title'],
      description: json['description'],
      companyName: json['company_name'],
      location: json['location'],
      originalUrl: json['original_url'],
      scrapedAt: DateTime.parse(json['scraped_at']),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'title': title,
      'description': description,
      'company_name': companyName,
      'location': location,
      'original_url': originalUrl,
      'scraped_at': scrapedAt.toIso8601String(),
    };
  }

  String get locationDisplay => location ?? 'Remote';
}

/// Job feed response
class JobFeedResponse {
  final List<Job> jobs;
  final int total;
  final bool hasMore;

  JobFeedResponse({
    required this.jobs,
    required this.total,
    required this.hasMore,
  });

  factory JobFeedResponse.fromJson(Map<String, dynamic> json) {
    return JobFeedResponse(
      jobs: (json['jobs'] as List).map((j) => Job.fromJson(j)).toList(),
      total: json['total'],
      hasMore: json['has_more'],
    );
  }
}
