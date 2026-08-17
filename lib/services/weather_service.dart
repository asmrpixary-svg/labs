import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:latlong2/latlong.dart';
import '../config/env_config.dart';
import '../models/route_weather.dart';

class WeatherService {
  final http.Client _client;

  WeatherService({http.Client? client}) : _client = client ?? http.Client();

  static Map<String, dynamic> _parseWmoCode(int code) {
    if (code == 0) return {'text': 'Açık', 'code': 'clear'};
    if (code == 1 || code == 2 || code == 3) return {'text': 'Parçalı Bulutlu', 'code': 'cloudy'};
    if (code == 45 || code == 48) return {'text': 'Sisli', 'code': 'fog'};
    if (code >= 51 && code <= 55) return {'text': 'Hafif Çiseleme', 'code': 'rain'};
    if (code >= 61 && code <= 65) return {'text': 'Yağmurlu', 'code': 'rain'};
    if (code >= 66 && code <= 67) return {'text': 'Dondurucu Yağmur', 'code': 'heavy_rain'};
    if (code >= 71 && code <= 77) return {'text': 'Kar Yağışlı', 'code': 'snow'};
    if (code >= 80 && code <= 82) return {'text': 'Sağanak Yağış', 'code': 'heavy_rain'};
    if (code >= 85 && code <= 86) return {'text': 'Yoğun Kar', 'code': 'snow'};
    if (code >= 95) return {'text': 'Fırtına / Gökgürültülü', 'code': 'heavy_rain'};
    return {'text': 'Açık', 'code': 'clear'};
  }

  Future<RouteWeatherInfo?> fetchPointWeather({
    required LatLng point,
    required String locationName,
    required int estimatedMinutesAhead,
  }) async {
    final url = Uri.parse(
        '${EnvConfig.openMeteoBaseUrl}/forecast?latitude=${point.latitude}&longitude=${point.longitude}&current_weather=true&hourly=precipitation_probability');

    try {
      final response = await _client.get(url);
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        final currentWeather = data['current_weather'];
        final double temp = (currentWeather['temperature'] as num).toDouble();
        final double wind = (currentWeather['windspeed'] as num).toDouble();
        final int weatherCode = (currentWeather['weathercode'] as num).toInt();

        final parsed = _parseWmoCode(weatherCode);

        double prob = 0.0;
        if (data['hourly'] != null && data['hourly']['precipitation_probability'] != null) {
          final List probList = data['hourly']['precipitation_probability'];
          if (probList.isNotEmpty) {
            prob = (probList[0] as num).toDouble();
          }
        }

        return RouteWeatherInfo(
          location: point,
          locationName: locationName,
          temperatureC: temp,
          conditionText: parsed['text'],
          conditionCode: parsed['code'],
          precipitationProbability: prob,
          windSpeedKmH: wind,
          estimatedMinutesAhead: estimatedMinutesAhead,
        );
      }
    } catch (_) {}
    return null;
  }

  Future<List<RouteWeatherInfo>> analyzeRouteWeather(List<LatLng> polylinePoints, double totalDurationMinutes) async {
    if (polylinePoints.isEmpty) return [];

    final List<RouteWeatherInfo> weatherList = [];

    final int midwayIndex = (polylinePoints.length / 2).floor();
    final List<Map<String, dynamic>> waypoints = [
      {
        'point': polylinePoints[midwayIndex],
        'name': 'Güzergâh Üzeri (Orta Nokta)',
        'minutes': (totalDurationMinutes * 0.5).round(),
      },
      {
        'point': polylinePoints.last,
        'name': 'Varış Bölgesi',
        'minutes': totalDurationMinutes.round(),
      },
    ];

    for (var wp in waypoints) {
      final weather = await fetchPointWeather(
        point: wp['point'] as LatLng,
        locationName: wp['name'] as String,
        estimatedMinutesAhead: wp['minutes'] as int,
      );
      if (weather != null) {
        weatherList.add(weather);
      }
    }

    return weatherList;
  }
}
