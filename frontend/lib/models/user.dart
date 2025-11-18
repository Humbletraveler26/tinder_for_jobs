/// User model
class User {
  final int id;
  final String email;
  final DateTime createdAt;
  final String? baseCvGcsPath;

  User({
    required this.id,
    required this.email,
    required this.createdAt,
    this.baseCvGcsPath,
  });

  factory User.fromJson(Map<String, dynamic> json) {
    return User(
      id: json['id'],
      email: json['email'],
      createdAt: DateTime.parse(json['created_at']),
      baseCvGcsPath: json['base_cv_gcs_path'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'email': email,
      'created_at': createdAt.toIso8601String(),
      'base_cv_gcs_path': baseCvGcsPath,
    };
  }

  bool get hasBaseCV => baseCvGcsPath != null && baseCvGcsPath!.isNotEmpty;
}
