import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/test_model.dart';


class ApiService {
  Future<List<dynamic>> getHistory(int userId) async {
    final response = await http.get(
      Uri.parse('$baseUrl/api/auth/history/$userId'),
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    } else {
      throw Exception('Failed to load history');
    }
  }
  static const String baseUrl = 'http://192.168.100.43:5000'; // Change to your IP

  Future<TestResult> testWebsite(String url, List<String> tests, int userId) async {
    try {
      print("START REQUEST");

      final response = await http.post(
        Uri.parse('$baseUrl/test'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'url': url,
          'tests': tests,
          'user_id': userId,
        }),
      );

      print("STATUS: ${response.statusCode}");
      print("BODY: ${response.body}");

      final Map<String, dynamic> result = jsonDecode(response.body);

      print("PARSED RESULT: $result");

      // AI REQUEST
      final aiResponse = await http.post(
        Uri.parse('$baseUrl/api/ai-suggest'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'url': url,
          'score': result['score'] ?? 0,
          'total': result['links']?['total'] ?? 0,
          'working': result['links']?['working'] ?? 0,
          'broken': result['links']?['broken'] ?? 0,
        }),
      );

      print("AI STATUS: ${aiResponse.statusCode}");
      print("AI BODY: ${aiResponse.body}");

      if (aiResponse.statusCode == 200) {
        result['ai'] = jsonDecode(aiResponse.body);
      }

      return TestResult.fromJson(result);
    } catch (e) {
      throw Exception("Failed: $e");
    }
  }

  Future<bool> checkServerStatus() async {
    try {
      final response = await http
          .get(Uri.parse('$baseUrl/health'))
          .timeout(Duration(seconds: 5));

      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }
}
