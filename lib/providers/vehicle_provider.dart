import 'package:flutter/foundation.dart';
import '../models/vehicle_profile.dart';
import '../services/storage_service.dart';

class VehicleProvider extends ChangeNotifier {
  final StorageService _storageService;
  VehicleProfile _profile;

  VehicleProvider(this._storageService)
      : _profile = _storageService.getVehicleProfile() ??
            const VehicleProfile(
              id: 'default_vehicle',
              name: 'Aracım',
              type: VehicleType.benzin,
              selectedFuelBrands: ['Hepsi'],
              selectedEvNetworks: ['Hepsi'],
              reminderThresholdKm: 400.0,
              isStationReminderEnabled: true,
              isSmartBreakEnabled: true,
            );

  VehicleProfile get profile => _profile;
  VehicleType get vehicleType => _profile.type;
  bool get isElectric => _profile.isElectric;
  double get reminderThresholdKm => _profile.reminderThresholdKm;
  List<String> get activeBrandsOrNetworks =>
      isElectric ? _profile.selectedEvNetworks : _profile.selectedFuelBrands;

  bool get isStationReminderEnabled => _profile.isStationReminderEnabled;
  bool get isSmartBreakEnabled => _profile.isSmartBreakEnabled;

  Future<void> updateVehicleProfile(VehicleProfile newProfile) async {
    _profile = newProfile;
    await _storageService.saveVehicleProfile(_profile);
    notifyListeners();
  }

  Future<void> setVehicleType(VehicleType type) async {
    double newThreshold = type.isElectricCapable ? 200.0 : 400.0;
    _profile = _profile.copyWith(
      type: type,
      reminderThresholdKm: newThreshold,
    );
    await _storageService.saveVehicleProfile(_profile);
    notifyListeners();
  }

  Future<void> updateFuelBrands(List<String> brands) async {
    _profile = _profile.copyWith(selectedFuelBrands: brands);
    await _storageService.saveVehicleProfile(_profile);
    notifyListeners();
  }

  Future<void> updateEvNetworks(List<String> networks) async {
    _profile = _profile.copyWith(selectedEvNetworks: networks);
    await _storageService.saveVehicleProfile(_profile);
    notifyListeners();
  }

  Future<void> setReminderThreshold(double km) async {
    _profile = _profile.copyWith(reminderThresholdKm: km);
    await _storageService.saveVehicleProfile(_profile);
    notifyListeners();
  }

  Future<void> toggleStationReminder(bool enabled) async {
    _profile = _profile.copyWith(isStationReminderEnabled: enabled);
    await _storageService.saveVehicleProfile(_profile);
    notifyListeners();
  }

  Future<void> toggleSmartBreak(bool enabled) async {
    _profile = _profile.copyWith(isSmartBreakEnabled: enabled);
    await _storageService.saveVehicleProfile(_profile);
    notifyListeners();
  }
}
