enum VehicleType {
  benzin('Benzin', false),
  dizel('Dizel', false),
  hibrit('Hibrit', false),
  pluginHybrid('Plug-in Hybrid', true),
  elektrikli('Elektrikli', true);

  final String label;
  final bool isElectricCapable;

  const VehicleType(this.label, this.isElectricCapable);

  static VehicleType fromString(String value) {
    return VehicleType.values.firstWhere(
      (e) => e.name == value || e.label == value,
      orElse: () => VehicleType.benzin,
    );
  }
}

class VehicleProfile {
  final String id;
  final String name;
  final VehicleType type;
  final List<String> selectedFuelBrands;
  final List<String> selectedEvNetworks;
  final double reminderThresholdKm;
  final bool isStationReminderEnabled;
  final bool isSmartBreakEnabled;

  const VehicleProfile({
    required this.id,
    required this.name,
    required this.type,
    required this.selectedFuelBrands,
    required this.selectedEvNetworks,
    required this.reminderThresholdKm,
    this.isStationReminderEnabled = true,
    this.isSmartBreakEnabled = true,
  });

  bool get isElectric => type.isElectricCapable;

  Map<String, dynamic> toJson() => {
        'id': id,
        'name': name,
        'type': type.name,
        'selectedFuelBrands': selectedFuelBrands,
        'selectedEvNetworks': selectedEvNetworks,
        'reminderThresholdKm': reminderThresholdKm,
        'isStationReminderEnabled': isStationReminderEnabled,
        'isSmartBreakEnabled': isSmartBreakEnabled,
      };

  factory VehicleProfile.fromJson(Map<String, dynamic> json) {
    final type = VehicleType.fromString(json['type'] ?? 'benzin');
    return VehicleProfile(
      id: json['id'] ?? 'default_vehicle',
      name: json['name'] ?? 'Araç Profile',
      type: type,
      selectedFuelBrands: List<String>.from(json['selectedFuelBrands'] ?? ['Hepsi']),
      selectedEvNetworks: List<String>.from(json['selectedEvNetworks'] ?? ['Hepsi']),
      reminderThresholdKm: (json['reminderThresholdKm'] as num?)?.toDouble() ??
          (type.isElectricCapable ? 200.0 : 400.0),
      isStationReminderEnabled: json['isStationReminderEnabled'] ?? true,
      isSmartBreakEnabled: json['isSmartBreakEnabled'] ?? true,
    );
  }

  VehicleProfile copyWith({
    String? id,
    String? name,
    VehicleType? type,
    List<String>? selectedFuelBrands,
    List<String>? selectedEvNetworks,
    double? reminderThresholdKm,
    bool? isStationReminderEnabled,
    bool? isSmartBreakEnabled,
  }) {
    return VehicleProfile(
      id: id ?? this.id,
      name: name ?? this.name,
      type: type ?? this.type,
      selectedFuelBrands: selectedFuelBrands ?? this.selectedFuelBrands,
      selectedEvNetworks: selectedEvNetworks ?? this.selectedEvNetworks,
      reminderThresholdKm: reminderThresholdKm ?? this.reminderThresholdKm,
      isStationReminderEnabled: isStationReminderEnabled ?? this.isStationReminderEnabled,
      isSmartBreakEnabled: isSmartBreakEnabled ?? this.isSmartBreakEnabled,
    );
  }
}
