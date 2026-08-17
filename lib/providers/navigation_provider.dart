import 'dart:async';
import 'package:flutter/foundation.dart';
import 'package:geolocator/geolocator.dart';
import 'package:latlong2/latlong.dart';
import '../config/env_config.dart';
import '../models/poi.dart';
import '../models/route_weather.dart';
import '../services/osrm_service.dart';
import '../services/poi_service.dart';
import '../services/storage_service.dart';
import '../services/traffic_service.dart';
import '../services/weather_service.dart';
import '../utils/directional_filter.dart';

enum NavigationStatus { idle, searching, routed, navigating }

class SmartBreakAlert {
  final PointOfInterest restPoi;
  final double distanceAheadKm;
  final String message;

  SmartBreakAlert({
    required this.restPoi,
    required this.distanceAheadKm,
    required this.message,
  });
}

class StationReminderAlert {
  final PointOfInterest firstStation;
  final double distanceAheadKm;
  final double drivenKmSinceLastStation;
  final String message;

  StationReminderAlert({
    required this.firstStation,
    required this.distanceAheadKm,
    required this.drivenKmSinceLastStation,
    required this.message,
  });
}

class NavigationProvider extends ChangeNotifier {
  final OsrmService _osrmService;
  final WeatherService _weatherService;
  final StorageService _storageService;

  NavigationStatus _status = NavigationStatus.idle;
  LatLng _currentLocation = const LatLng(EnvConfig.defaultLat, EnvConfig.defaultLng);
  double _currentHeading = 0.0;
  double _currentSpeedKmH = 0.0;
  bool _isLocationInitialized = false;

  RouteResult? _activeRoute;
  String? _destinationName;

  List<DirectionalPoiResult> _directionalPois = [];
  List<RouteWeatherInfo> _routeWeatherAlerts = [];
  TrafficTrendAlert? _trafficTrendAlert;
  SmartBreakAlert? _smartBreakAlert;
  StationReminderAlert? _stationReminderAlert;

  Set<String> _dismissedPoiIds = {};
  double _drivenDistanceSinceStationKm = 0.0;
  DateTime? _drivingStartTime;
  StreamSubscription<Position>? _positionSubscription;

  NavigationProvider(
    this._osrmService,
    this._weatherService,
    this._storageService,
  ) {
    _dismissedPoiIds = _storageService.getIgnoredPoiIds();
    _drivenDistanceSinceStationKm = _storageService.getDrivenDistanceSinceStation();
    _initLiveGpsTracking();
  }

  NavigationStatus get status => _status;
  LatLng get currentLocation => _currentLocation;
  double get currentHeading => _currentHeading;
  double get currentSpeedKmH => _currentSpeedKmH;
  bool get isLocationInitialized => _isLocationInitialized;
  RouteResult? get activeRoute => _activeRoute;
  String? get destinationName => _destinationName;

  List<DirectionalPoiResult> get directionalPois => _directionalPois;
  List<RouteWeatherInfo> get routeWeatherAlerts => _routeWeatherAlerts;
  TrafficTrendAlert? get trafficTrendAlert => _trafficTrendAlert;
  SmartBreakAlert? get smartBreakAlert => _smartBreakAlert;
  StationReminderAlert? get stationReminderAlert => _stationReminderAlert;

  Future<void> _initLiveGpsTracking() async {
    try {
      bool serviceEnabled = await Geolocator.isLocationServiceEnabled();
      if (!serviceEnabled) return;

      LocationPermission permission = await Geolocator.checkPermission();
      if (permission == LocationPermission.denied) {
        permission = await Geolocator.requestPermission();
        if (permission == LocationPermission.denied) return;
      }
      if (permission == LocationPermission.deniedForever) return;

      Position lastPos = await Geolocator.getCurrentPosition(
        locationSettings: const LocationSettings(accuracy: LocationAccuracy.high),
      );
      _updateFromPosition(lastPos);

      _positionSubscription = Geolocator.getPositionStream(
        locationSettings: const LocationSettings(
          accuracy: LocationAccuracy.high,
          distanceFilter: 5,
        ),
      ).listen(_updateFromPosition);
    } catch (_) {}
  }

  void _updateFromPosition(Position pos) {
    _currentLocation = LatLng(pos.latitude, pos.longitude);
    _isLocationInitialized = true;
    _currentHeading = pos.heading;

    double parsedSpeed = pos.speed > 0.1 ? (pos.speed * 3.6) : 0.0;
    _currentSpeedKmH = double.parse(parsedSpeed.toStringAsFixed(1));

    notifyListeners();
  }

  Future<void> calculateAndSetRoute({
    required LatLng destination,
    required String destinationName,
    required bool isElectric,
    required List<String> selectedBrands,
    required double stationReminderThresholdKm,
  }) async {
    _status = NavigationStatus.searching;
    _destinationName = destinationName;
    notifyListeners();

    final route = await _osrmService.calculateRoute(_currentLocation, destination);

    if (route != null && route.polylinePoints.isNotEmpty) {
      _activeRoute = route;
      _status = NavigationStatus.routed;

      final rawPois = PoiService.getFilteredPois(
        isElectric: isElectric,
        selectedBrandsOrNetworks: selectedBrands,
      );

      _directionalPois = DirectionalFilter.filterPoisOnRoute(
        routePolyline: route.polylinePoints,
        rawPois: rawPois,
      );

      _routeWeatherAlerts = await _weatherService.analyzeRouteWeather(
        route.polylinePoints,
        route.durationMinutes,
      );

      _checkSmartBreakAlert();

      _checkStationReminderAlert(
        isElectric: isElectric,
        thresholdKm: stationReminderThresholdKm,
      );

      notifyListeners();
    } else {
      _status = NavigationStatus.idle;
      notifyListeners();
    }
  }

  void startNavigation() {
    if (_activeRoute != null) {
      _status = NavigationStatus.navigating;
      _drivingStartTime = DateTime.now();
      notifyListeners();
    }
  }

  void cancelNavigation() {
    _status = NavigationStatus.idle;
    _activeRoute = null;
    _destinationName = null;
    _directionalPois = [];
    _routeWeatherAlerts = [];
    _trafficTrendAlert = null;
    _smartBreakAlert = null;
    _stationReminderAlert = null;
    notifyListeners();
  }

  void _checkSmartBreakAlert() {
    _smartBreakAlert = null;

    final restPois = _directionalPois
        .where((p) => p.poi.category == PoiCategory.restArea && !_dismissedPoiIds.contains(p.poi.id))
        .toList();

    if (restPois.isNotEmpty) {
      final nearestRest = restPois.first;
      _smartBreakAlert = SmartBreakAlert(
        restPoi: nearestRest.poi,
        distanceAheadKm: nearestRest.realDrivingDistanceKm,
        message:
            'Uzun süredir araç kullanıyorsunuz. ${nearestRest.realDrivingDistanceKm.toStringAsFixed(1).replaceAll('.', ',')} km ileride güzergâhınız üzerinde dinlenme tesisi var.',
      );
    }
  }

  void _checkStationReminderAlert({
    required bool isElectric,
    required double thresholdKm,
  }) {
    _stationReminderAlert = null;

    if (_drivenDistanceSinceStationKm >= thresholdKm || _activeRoute != null) {
      final stationPois = _directionalPois
          .where((p) =>
              (isElectric ? p.poi.category == PoiCategory.evCharger : p.poi.category == PoiCategory.fuel) &&
              !_dismissedPoiIds.contains(p.poi.id))
          .toList();

      if (stationPois.isNotEmpty) {
        final firstStation = stationPois.first;
        final unit = isElectric ? 'şarj istasyonuna' : 'yakıt istasyonuna';
        _stationReminderAlert = StationReminderAlert(
          firstStation: firstStation.poi,
          distanceAheadKm: firstStation.realDrivingDistanceKm,
          drivenKmSinceLastStation: _drivenDistanceSinceStationKm,
          message:
              'Son ${thresholdKm.toInt()} km boyunca $unit girmediniz. İlk istasyon ${firstStation.realDrivingDistanceKm.toStringAsFixed(1).replaceAll('.', ',')} km ileride.',
        );
      }
    }
  }

  Future<void> dismissSmartBreak(String poiId) async {
    _dismissedPoiIds.add(poiId);
    await _storageService.addIgnoredPoiId(poiId);
    _smartBreakAlert = null;
    notifyListeners();
  }

  Future<void> dismissStationReminder(String poiId) async {
    _dismissedPoiIds.add(poiId);
    await _storageService.addIgnoredPoiId(poiId);
    _stationReminderAlert = null;
    notifyListeners();
  }

  void triggerDemoTrafficAlert() {
    _trafficTrendAlert = TrafficService.detectTrafficTrend(
      historicalSpeedSamples: [],
      distanceAheadKm: 2.4,
      forceDemo: true,
    );
    notifyListeners();
  }

  void dismissTrafficAlert() {
    _trafficTrendAlert = null;
    notifyListeners();
  }

  @override
  void dispose() {
    _positionSubscription?.cancel();
    super.dispose();
  }
}
