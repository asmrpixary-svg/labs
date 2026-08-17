import 'package:flutter/foundation.dart';
import '../models/fuel_log.dart';
import '../services/storage_service.dart';

class FuelTrackerProvider extends ChangeNotifier {
  final StorageService _storageService;
  List<FuelLog> _logs = [];

  FuelTrackerProvider(this._storageService) {
    _loadLogs();
  }

  List<FuelLog> get logs => List.unmodifiable(_logs);

  FuelStats get stats => FuelStats.fromLogs(_logs);

  void _loadLogs() {
    _logs = _storageService.getFuelLogs();
    _logs.sort((a, b) => b.date.compareTo(a.date));
    notifyListeners();
  }

  Future<void> addLog({
    required double odometerKm,
    required double liters,
    required double totalCostTl,
    required String fuelType,
    String? stationName,
    DateTime? date,
  }) async {
    final log = FuelLog(
      id: DateTime.now().millisecondsSinceEpoch.toString(),
      odometerKm: odometerKm,
      liters: liters,
      totalCostTl: totalCostTl,
      fuelType: fuelType,
      stationName: stationName,
      date: date ?? DateTime.now(),
    );

    _logs.insert(0, log);
    await _storageService.addFuelLog(log);

    await _storageService.resetDrivenDistanceSinceStation();

    notifyListeners();
  }

  Future<void> deleteLog(String id) async {
    _logs.removeWhere((item) => item.id == id);
    await _storageService.deleteFuelLog(id);
    notifyListeners();
  }
}
