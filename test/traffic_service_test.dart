import 'package:flutter_test/flutter_test.dart';
import 'package:routemind/services/traffic_service.dart';

void main() {
  group('TrafficService Trend Analysis Tests', () {
    test('Detects speed drop trend (70 km/h -> 50 km/h -> 30 km/h)', () {
      final now = DateTime.now();
      final samples = [
        SpeedSample(now.subtract(const Duration(minutes: 10)), 70.0),
        SpeedSample(now.subtract(const Duration(minutes: 5)), 50.0),
        SpeedSample(now, 30.0),
      ];

      final alert = TrafficService.detectTrafficTrend(
        historicalSpeedSamples: samples,
        distanceAheadKm: 2.4,
      );

      expect(alert, isNotNull);
      expect(alert!.state, equals(TrafficTrendState.slowingDown));
      expect(alert.message, equals('2,4 km ileride trafik yoğunluğu artıyor.'));
      expect(alert.isDemoMode, isFalse);
    });

    test('Returns null when speed remains steady', () {
      final now = DateTime.now();
      final samples = [
        SpeedSample(now.subtract(const Duration(minutes: 10)), 90.0),
        SpeedSample(now.subtract(const Duration(minutes: 5)), 88.0),
        SpeedSample(now, 85.0),
      ];

      final alert = TrafficService.detectTrafficTrend(
        historicalSpeedSamples: samples,
        distanceAheadKm: 5.0,
      );

      expect(alert, isNull);
    });

    test('Handles explicit demo mode alert cleanly', () {
      final alert = TrafficService.detectTrafficTrend(
        historicalSpeedSamples: [],
        distanceAheadKm: 2.4,
        forceDemo: true,
      );

      expect(alert, isNotNull);
      expect(alert!.isDemoMode, isTrue);
      expect(alert.message, contains('DEMO MODU'));
    });
  });
}
