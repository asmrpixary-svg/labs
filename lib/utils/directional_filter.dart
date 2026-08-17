import 'dart:math' as math;
import 'package:latlong2/latlong.dart';
import '../models/poi.dart';

class DirectionalPoiResult {
  final PointOfInterest poi;
  final double realDrivingDistanceKm;
  final double routeBearingAtNearestSegment;
  final bool isAccessibleInDriverDirection;
  final bool isOppositeLane;

  DirectionalPoiResult({
    required this.poi,
    required this.realDrivingDistanceKm,
    required this.routeBearingAtNearestSegment,
    required this.isAccessibleInDriverDirection,
    required this.isOppositeLane,
  });
}

class DirectionalFilter {
  static const Distance _distanceCalc = Distance();

  static double calculateBearing(LatLng start, LatLng end) {
    final double startLat = _degreesToRadians(start.latitude);
    final double startLng = _degreesToRadians(start.longitude);
    final double endLat = _degreesToRadians(end.latitude);
    final double endLng = _degreesToRadians(end.longitude);

    final double dLng = endLng - startLng;

    final double y = math.sin(dLng) * math.cos(endLat);
    final double x = math.cos(startLat) * math.sin(endLat) -
        math.sin(startLat) * math.cos(endLat) * math.cos(dLng);

    double bearing = math.atan2(y, x);
    bearing = _radiansToDegrees(bearing);
    return (bearing + 360) % 360;
  }

  static double bearingDifference(double b1, double b2) {
    double diff = (b1 - b2).abs() % 360;
    return diff > 180 ? 360 - diff : diff;
  }

  static double _degreesToRadians(double degrees) => degrees * math.pi / 180.0;
  static double _radiansToDegrees(double radians) => radians * 180.0 / math.pi;

  static List<DirectionalPoiResult> filterPoisOnRoute({
    required List<LatLng> routePolyline,
    required List<PointOfInterest> rawPois,
    double maxPerpendicularDistanceMeters = 300.0,
    double maxBearingDeltaDegrees = 65.0,
  }) {
    if (routePolyline.length < 2 || rawPois.isEmpty) {
      return [];
    }

    final List<DirectionalPoiResult> results = [];

    for (var poi in rawPois) {
      double minDistanceMeters = double.infinity;
      int nearestSegmentIndex = -1;
      double accumDistanceToNearestSegmentKm = 0.0;

      double runningDistanceKm = 0.0;

      for (int i = 0; i < routePolyline.length - 1; i++) {
        final p1 = routePolyline[i];
        final p2 = routePolyline[i + 1];
        final segmentLenMeters = _distanceCalc.as(LengthUnit.Meter, p1, p2);

        final distToStartMeters = _distanceCalc.as(LengthUnit.Meter, poi.location, p1);

        if (distToStartMeters < minDistanceMeters) {
          minDistanceMeters = distToStartMeters;
          nearestSegmentIndex = i;
          accumDistanceToNearestSegmentKm = runningDistanceKm;
        }

        runningDistanceKm += (segmentLenMeters / 1000.0);
      }

      if (nearestSegmentIndex == -1 || minDistanceMeters > maxPerpendicularDistanceMeters) {
        continue;
      }

      final segStart = routePolyline[nearestSegmentIndex];
      final segEnd = routePolyline[nearestSegmentIndex + 1];
      final double routeBearing = calculateBearing(segStart, segEnd);

      final double bearingDiff = bearingDifference(routeBearing, poi.roadBearing);

      final bool isOppositeLane = bearingDiff > 110.0;

      final bool isAccessibleInDriverDirection = bearingDiff <= maxBearingDeltaDegrees && !isOppositeLane;

      if (isAccessibleInDriverDirection) {
        final double distFromSegStart = _distanceCalc.as(LengthUnit.Meter, segStart, poi.location) / 1000.0;
        final double realDrivingDistanceKm = accumDistanceToNearestSegmentKm + distFromSegStart;

        results.add(
          DirectionalPoiResult(
            poi: poi,
            realDrivingDistanceKm: realDrivingDistanceKm,
            routeBearingAtNearestSegment: routeBearing,
            isAccessibleInDriverDirection: true,
            isOppositeLane: false,
          ),
        );
      }
    }

    results.sort((a, b) => a.realDrivingDistanceKm.compareTo(b.realDrivingDistanceKm));

    return results;
  }
}
