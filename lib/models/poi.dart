import 'package:latlong2/latlong.dart';

enum PoiCategory {
  fuel('Benzinlik'),
  evCharger('Şarj İstasyonu'),
  restArea('Dinlenme Tesisi');

  final String label;
  const PoiCategory(this.label);
}

class PointOfInterest {
  final String id;
  final String name;
  final PoiCategory category;
  final String brandOrNetwork;
  final LatLng location;
  final double roadBearing;
  final String accessibleSide;
  final double? chargerPowerKw;
  final String? socketType;
  final int? availableSockets;
  final int? totalSockets;
  final String? description;
  final bool isDemoData;

  const PointOfInterest({
    required this.id,
    required this.name,
    required this.category,
    required this.brandOrNetwork,
    required this.location,
    required this.roadBearing,
    this.accessibleSide = 'right',
    this.chargerPowerKw,
    this.socketType,
    this.availableSockets,
    this.totalSockets,
    this.description,
    this.isDemoData = false,
  });

  Map<String, dynamic> toJson() => {
        'id': id,
        'name': name,
        'category': category.name,
        'brandOrNetwork': brandOrNetwork,
        'latitude': location.latitude,
        'longitude': location.longitude,
        'roadBearing': roadBearing,
        'accessibleSide': accessibleSide,
        'chargerPowerKw': chargerPowerKw,
        'socketType': socketType,
        'availableSockets': availableSockets,
        'totalSockets': totalSockets,
        'description': description,
        'isDemoData': isDemoData,
      };

  factory PointOfInterest.fromJson(Map<String, dynamic> json) => PointOfInterest(
        id: json['id'],
        name: json['name'],
        category: PoiCategory.values.firstWhere((e) => e.name == json['category']),
        brandOrNetwork: json['brandOrNetwork'],
        location: LatLng(
          (json['latitude'] as num).toDouble(),
          (json['longitude'] as num).toDouble(),
        ),
        roadBearing: (json['roadBearing'] as num).toDouble(),
        accessibleSide: json['accessibleSide'] ?? 'right',
        chargerPowerKw: (json['chargerPowerKw'] as num?)?.toDouble(),
        socketType: json['socketType'],
        availableSockets: json['availableSockets'] as int?,
        totalSockets: json['totalSockets'] as int?,
        description: json['description'],
        isDemoData: json['isDemoData'] ?? false,
      );
}
