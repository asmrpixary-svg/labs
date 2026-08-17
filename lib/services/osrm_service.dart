import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:latlong2/latlong.dart';
import '../config/env_config.dart';

class RouteStepInfo {
  final String instruction;
  final double distanceMeters;
  final double durationSeconds;
  final LatLng location;

  RouteStepInfo({
    required this.instruction,
    required this.distanceMeters,
    required this.durationSeconds,
    required this.location,
  });
}

class RouteResult {
  final List<LatLng> polylinePoints;
  final double totalDistanceMeters;
  final double totalDurationSeconds;
  final List<RouteStepInfo> steps;

  RouteResult({
    required this.polylinePoints,
    required this.totalDistanceMeters,
    required this.totalDurationSeconds,
    required this.steps,
  });

  double get distanceKm => totalDistanceMeters / 1000.0;
  double get durationMinutes => totalDurationSeconds / 60.0;
}

class SearchResultLocation {
  final String displayName;
  final LatLng location;

  SearchResultLocation({
    required this.displayName,
    required this.location,
  });
}

class OsrmService {
  final http.Client _client;

  OsrmService({http.Client? client}) : _client = client ?? http.Client();

  Future<List<SearchResultLocation>> searchDestination(String query) async {
    if (query.trim().isEmpty) return [];

    final url = Uri.parse(
        '${EnvConfig.nominatimBaseUrl}/search?q=${Uri.encodeComponent(query)}&format=json&countrycodes=tr&limit=5');

    try {
      final response = await _client.get(
        url,
        headers: {'User-Agent': 'RouteMind/1.0 (Smart Navigation Assistant)'},
      );

      if (response.statusCode == 200) {
        final List<dynamic> data = jsonDecode(response.body);
        return data.map((item) {
          final lat = double.parse(item['lat']);
          final lon = double.parse(item['lon']);
          final name = item['display_name'] as String;
          return SearchResultLocation(
            displayName: name,
            location: LatLng(lat, lon),
          );
        }).toList();
      }
    } catch (_) {}
    return [];
  }

  Future<RouteResult?> calculateRoute(LatLng origin, LatLng destination) async {
    final url = Uri.parse(
        '${EnvConfig.osrmBaseUrl}/route/v1/driving/'
        '${origin.longitude},${origin.latitude};'
        '${destination.longitude},${destination.latitude}'
        '?overview=full&geometries=geojson&steps=true');

    try {
      final response = await _client.get(url);
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        if (data['code'] == 'Ok' && (data['routes'] as List).isNotEmpty) {
          final route = data['routes'][0];
          final geometry = route['geometry'];
          final coordinates = geometry['coordinates'] as List;

          final List<LatLng> points = coordinates
              .map((c) => LatLng((c[1] as num).toDouble(), (c[0] as num).toDouble()))
              .toList();

          final List<RouteStepInfo> steps = [];
          final legs = route['legs'] as List;
          if (legs.isNotEmpty) {
            final stepsData = legs[0]['steps'] as List;
            for (var s in stepsData) {
              final maneuver = s['maneuver'];
              final stepLoc = LatLng(
                (maneuver['location'][1] as num).toDouble(),
                (maneuver['location'][0] as num).toDouble(),
              );
              steps.add(
                RouteStepInfo(
                  instruction: s['name'] ?? maneuver['type'] ?? 'Devam edin',
                  distanceMeters: (s['distance'] as num).toDouble(),
                  durationSeconds: (s['duration'] as num).toDouble(),
                  location: stepLoc,
                ),
              );
            }
          }

          return RouteResult(
            polylinePoints: points,
            totalDistanceMeters: (route['distance'] as num).toDouble(),
            totalDurationSeconds: (route['duration'] as num).toDouble(),
            steps: steps,
          );
        }
      }
    } catch (_) {}

    return RouteResult(
      polylinePoints: [origin, destination],
      totalDistanceMeters: const Distance().as(LengthUnit.Meter, origin, destination),
      totalDurationSeconds: (const Distance().as(LengthUnit.Meter, origin, destination) / 25.0),
      steps: [
        RouteStepInfo(
          instruction: 'Hedefe doğru ilerleyin',
          distanceMeters: const Distance().as(LengthUnit.Meter, origin, destination),
          durationSeconds: 300,
          location: origin,
        )
      ],
    );
  }
}
