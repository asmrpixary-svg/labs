import 'dart:convert';
import 'package:shared_preferences/shared_preferences.dart';
import '../models/vehicle_profile.dart';
import '../models/fuel_log.dart';

class StorageService {
  static const String _keyVehicleProfile = 'routemind_vehicle_profile';
  static const String _keyFuelLogs = 'routemind_fuel_logs';
  static const String _keyIgnoredPois = 'routemind_ignored_pois';
  static const String _keyLastStationDistanceKm = 'routemind_last_station_km';

  final SharedPreferences _prefs;

  StorageService(this._prefs);

  static Future<StorageService> init() async {
    final prefs = await SharedPreferences.getInstance();
    return StorageService(prefs);
  }

  Future<void> saveVehicleProfile(VehicleProfile profile) async {
    final jsonStr = jsonEncode(profile.toJson());
    await _prefs.setString(_keyVehicleProfile, jsonStr);
  }

  VehicleProfile? getVehicleProfile() {
    final jsonStr = _prefs.getString(_keyVehicleProfile);
    if (jsonStr == null || jsonStr.isEmpty) return null;
    try {
      final Map<String, dynamic> json = jsonDecode(jsonStr);
      return VehicleProfile.fromJson(json);
    } catch (_) {
      return null;
    }
  }

  Future<void> saveFuelLogs(List<FuelLog> logs) async {
    final jsonList = logs.map((log) => log.toJson()).toList();
    await _prefs.setString(_keyFuelLogs, jsonEncode(jsonList));
  }

  List<FuelLog> getFuelLogs() {
    final jsonStr = _prefs.getString(_keyFuelLogs);
    if (jsonStr == null || jsonStr.isEmpty) return [];
    try {
      final List<dynamic> jsonList = jsonDecode(jsonStr);
      return jsonList.map((e) => FuelLog.fromJson(e as Map<String, dynamic>)).toList();
    } catch (_) {
      return [];
    }
  }

  Future<void> addFuelLog(FuelLog log) async {
    final logs = getFuelLogs();
    logs.add(log);
    await saveFuelLogs(logs);
  }

  Future<void> deleteFuelLog(String id) async {
    final logs = getFuelLogs();
    logs.removeWhere((item) => item.id == id);
    await saveFuelLogs(logs);
  }

  Set<String> getIgnoredPoiIds() {
    final List<String>? list = _prefs.getStringList(_keyIgnoredPois);
    return list != null ? list.toSet() : <String>{};
  }

  Future<void> addIgnoredPoiId(String poiId) async {
    final set = getIgnoredPoiIds();
    set.add(poiId);
    await _prefs.setStringList(_keyIgnoredPois, set.toList());
  }

  Future<void> clearIgnoredPoiIds() async {
    await _prefs.remove(_keyIgnoredPois);
  }

  double getDrivenDistanceSinceStation() {
    return _prefs.getDouble(_keyLastStationDistanceKm) ?? 0.0;
  }

  Future<void> saveDrivenDistanceSinceStation(double km) async {
    await _prefs.setDouble(_keyLastStationDistanceKm, km);
  }

  Future<void> resetDrivenDistanceSinceStation() async {
    await _prefs.setDouble(_keyLastStationDistanceKm, 0.0);
  }
}
