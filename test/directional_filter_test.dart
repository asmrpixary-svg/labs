import 'package:flutter_test/flutter_test.dart';
import 'package:latlong2/latlong.dart';
import 'package:routemind/models/poi.dart';
import 'package:routemind/utils/directional_filter.dart';

void main() {
  group('DirectionalFilter Algorithm Tests', () {
    test('Calculates bearing between two points correctly', () {
      final p1 = const LatLng(40.0, 30.0);
      final p2 = const LatLng(40.0, 31.0);
      final bearing = DirectionalFilter.calculateBearing(p1, p2);
      expect(bearing, closeTo(90.0, 2.0));

      final pNorth1 = const LatLng(40.0, 30.0);
      final pNorth2 = const LatLng(41.0, 30.0);
      final bearingNorth = DirectionalFilter.calculateBearing(pNorth1, pNorth2);
      expect(bearingNorth, closeTo(0.0, 2.0));
    });

    test('Bearing difference calculation handles wraparound across 360/0 degrees', () {
      expect(DirectionalFilter.bearingDifference(10, 350), closeTo(20.0, 0.1));
      expect(DirectionalFilter.bearingDifference(90, 270), closeTo(180.0, 0.1));
      expect(DirectionalFilter.bearingDifference(105, 108), closeTo(3.0, 0.1));
    });

    test('Filters out OPPOSITE LANE stations effectively', () {
      final routePolyline = [
        const LatLng(40.8000, 29.5000),
        const LatLng(40.7800, 29.6000),
        const LatLng(40.7600, 29.7000),
      ];

      const sameDirectionPoi = PointOfInterest(
        id: 'shell_same',
        name: 'Shell Ankara Yönü',
        category: PoiCategory.fuel,
        brandOrNetwork: 'Shell',
        location: LatLng(40.7801, 29.6005),
        roadBearing: 105.0,
      );

      const oppositeLanePoi = PointOfInterest(
        id: 'shell_opposite',
        name: 'Shell Istanbul Yönü (Karşı Şerit)',
        category: PoiCategory.fuel,
        brandOrNetwork: 'Shell',
        location: LatLng(40.7802, 29.6005),
        roadBearing: 285.0,
      );

      final results = DirectionalFilter.filterPoisOnRoute(
        routePolyline: routePolyline,
        rawPois: [sameDirectionPoi, oppositeLanePoi],
      );

      expect(results.length, equals(1));
      expect(results.first.poi.id, equals('shell_same'));
      expect(results.first.isAccessibleInDriverDirection, isTrue);
    });
  });
}
