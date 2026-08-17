class EnvConfig {
  static const String appName = 'RouteMind';
  static const String appVersion = '1.0.0';

  static const String osrmBaseUrl = String.fromEnvironment(
    'OSRM_BASE_URL',
    defaultValue: 'https://router.project-osrm.org',
  );

  static const String nominatimBaseUrl = String.fromEnvironment(
    'NOMINATIM_BASE_URL',
    defaultValue: 'https://nominatim.openstreetmap.org',
  );

  static const String openMeteoBaseUrl = String.fromEnvironment(
    'OPEN_METEO_BASE_URL',
    defaultValue: 'https://api.open-meteo.com/v1',
  );

  static const String mapTileUrl = String.fromEnvironment(
    'MAP_TILE_URL',
    defaultValue: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
  );

  static const double defaultLat = 39.9334;
  static const double defaultLng = 32.8597;

  static const double defaultIceReminderThresholdKm = 400.0;
  static const double defaultEvReminderThresholdKm = 200.0;

  static const int smartBreakMinutesThreshold = 120;
}
