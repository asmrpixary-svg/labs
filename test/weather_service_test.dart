import 'dart:convert';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:latlong2/latlong.dart';
import 'package:routemind/services/weather_service.dart';

void main() {
  group('WeatherService Tests', () {
    test('Parses Open-Meteo response and creates RouteWeatherInfo correctly', () async {
      final mockClient = MockClient((request) async {
        final mockJson = {
          'current_weather': {
            'temperature': 14.5,
            'windspeed': 18.2,
            'weathercode': 61,
          },
          'hourly': {
            'precipitation_probability': [75, 80, 60]
          }
        };
        return http.Response(jsonEncode(mockJson), 200);
      });

      final weatherService = WeatherService(client: mockClient);
      final weather = await weatherService.fetchPointWeather(
        point: const LatLng(40.75, 31.50),
        locationName: 'Bolu Geçidi',
        estimatedMinutesAhead: 20,
      );

      expect(weather, isNotNull);
      expect(weather!.temperatureC, equals(14.5));
      expect(weather.conditionCode, equals('rain'));
      expect(weather.precipitationProbability, equals(75.0));
      expect(weather.userFriendlyAlertMessage, contains('Yaklaşık 20 dakika sonra Yağmurlu bölgeye gireceksiniz'));
    });
  });
}
