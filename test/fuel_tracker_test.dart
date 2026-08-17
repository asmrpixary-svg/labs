import 'package:flutter_test/flutter_test.dart';
import 'package:routemind/models/fuel_log.dart';

void main() {
  group('FuelStats Calculations Unit Tests', () {
    test('Calculates average L/100km, TL/km and 100km cost accurately from multiple logs', () {
      final now = DateTime.now();
      final logs = [
        FuelLog(
          id: '1',
          odometerKm: 10000,
          liters: 40.0,
          totalCostTl: 1600.0,
          fuelType: 'Benzin',
          date: now.subtract(const Duration(days: 10)),
        ),
        FuelLog(
          id: '2',
          odometerKm: 10500,
          liters: 35.0,
          totalCostTl: 1470.0,
          fuelType: 'Benzin',
          date: now,
        ),
      ];

      final stats = FuelStats.fromLogs(logs);

      expect(stats.totalCostTl, equals(3070.0));
      expect(stats.totalLiters, equals(75.0));
      expect(stats.averageLitersPer100Km, closeTo(7.0, 0.1));
      expect(stats.costPerKmTl, closeTo(6.14, 0.05));
      expect(stats.costPer100KmTl, closeTo(614.0, 5.0));
    });

    test('Returns default zero values on empty log list', () {
      final stats = FuelStats.fromLogs([]);

      expect(stats.totalCostTl, equals(0.0));
      expect(stats.totalLiters, equals(0.0));
      expect(stats.averageLitersPer100Km, equals(0.0));
      expect(stats.costPerKmTl, equals(0.0));
      expect(stats.costPer100KmTl, equals(0.0));
    });
  });
}
