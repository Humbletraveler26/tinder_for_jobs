/// Generated CV model
class GeneratedCV {
  final int id;
  final int userId;
  final int jobId;
  final String gcsPathToPdf;
  final DateTime createdAt;

  GeneratedCV({
    required this.id,
    required this.userId,
    required this.jobId,
    required this.gcsPathToPdf,
    required this.createdAt,
  });

  factory GeneratedCV.fromJson(Map<String, dynamic> json) {
    return GeneratedCV(
      id: json['id'],
      userId: json['user_id'],
      jobId: json['job_id'],
      gcsPathToPdf: json['gcs_path_to_pdf'],
      createdAt: DateTime.parse(json['created_at']),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'user_id': userId,
      'job_id': jobId,
      'gcs_path_to_pdf': gcsPathToPdf,
      'created_at': createdAt.toIso8601String(),
    };
  }
}
