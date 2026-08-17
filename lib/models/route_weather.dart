import 'package:latlong2/latlong.dart';

class RouteWeatherInfo {
  final LatLng location;
  final String locationName;
  final double temperatureC;
  final String conditionText;
  final String conditionCode;
  final double precipitationProbability;
  final double windSpeedKmH;
  final int estimatedMinutesAhead;

  const RouteWeatherInfo({
    required this.location,
    required this.locationName,
    required this.temperatureC,
    required this.conditionText,
    required this.conditionCode,
    required this.precipitationProbability,
    required this.windSpeedKmH,
    required this.estimatedMinutesAhead,
  });

  bool get isSevere =>
      conditionCode == 'rain' ||
      conditionCode == 'heavy_rain' ||
      conditionCode == 'snow' ||
      conditionCode == 'fog' ||
      precipitationProbability > 60;

  String get userFriendlyAlertMessage {
    if (estimatedMinutesAhead <= 0) {
      return "Bulunduğunuz konumda hava: $conditionText ($temperatureC°C)";
    }
    return "Yaklaşık $estimatedMinutesAhead dakika sonra $conditionText bölgeye gireceksiniz ($temperatureC°C).";
  }
}
