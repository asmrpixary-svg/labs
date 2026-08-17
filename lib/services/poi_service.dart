import 'package:latlong2/latlong.dart';
import '../models/poi.dart';

class PoiService {
  static final List<PointOfInterest> _turkeyPois = [
    const PointOfInterest(
      id: 'poi_o4_east_shell_1',
      name: 'Shell - Gebze Kuzey Otoyolu Tesisleri (Ankara Yönü)',
      category: PoiCategory.fuel,
      brandOrNetwork: 'Shell',
      location: LatLng(40.8351, 29.4120),
      roadBearing: 105.0,
      accessibleSide: 'right',
      description: 'LPG, 24/7 Market, Mescit, Otomatik Yıkama',
    ),
    const PointOfInterest(
      id: 'poi_o4_east_opet_1',
      name: 'OPET - Dilovası Otoyol Tesisi (Ankara Yönü)',
      category: PoiCategory.fuel,
      brandOrNetwork: 'OPET',
      location: LatLng(40.7812, 29.5421),
      roadBearing: 102.0,
      accessibleSide: 'right',
      description: 'Ultra Temiz Tuvalet, Cafe, Otogaz',
    ),
    const PointOfInterest(
      id: 'poi_o4_east_zes_1',
      name: 'ZES High-Power EV Station - İzmit Doğu (Ankara Yönü)',
      category: PoiCategory.evCharger,
      brandOrNetwork: 'ZES',
      location: LatLng(40.7621, 29.9810),
      roadBearing: 108.0,
      accessibleSide: 'right',
      chargerPowerKw: 180.0,
      socketType: 'CCS2 (DC Fast)',
      availableSockets: 4,
      totalSockets: 4,
      description: '180 kW Ultra Hızlı Şarj',
    ),
    const PointOfInterest(
      id: 'poi_o4_east_trugo_1',
      name: 'Trugo 300kW Ultra-Fast - Bolu Dağı AVM (Ankara Yönü)',
      category: PoiCategory.evCharger,
      brandOrNetwork: 'Trugo',
      location: LatLng(40.7410, 31.5210),
      roadBearing: 110.0,
      accessibleSide: 'right',
      chargerPowerKw: 300.0,
      socketType: 'CCS2 Dual',
      availableSockets: 6,
      totalSockets: 6,
      description: '300 kW Trugo Şarj Ağı',
    ),
    const PointOfInterest(
      id: 'poi_o4_east_mola_bolu',
      name: 'Bolu Dağı Highway Dinlenme Tesisi (Ankara Yönü)',
      category: PoiCategory.restArea,
      brandOrNetwork: 'Highway AVM',
      location: LatLng(40.7380, 31.5300),
      roadBearing: 108.0,
      accessibleSide: 'right',
      description: 'Restoranlar, Oyun Alanı, Mescit, Dinlenme Parkı',
    ),
    const PointOfInterest(
      id: 'poi_o4_west_shell_opposite',
      name: 'Shell - Bolu Tesisleri (İstanbul Yönü - KARŞI ŞERİT)',
      category: PoiCategory.fuel,
      brandOrNetwork: 'Shell',
      location: LatLng(40.7390, 31.5280),
      roadBearing: 288.0,
      accessibleSide: 'right',
      description: 'Karşı şeritten erişim yoktur',
    ),
    const PointOfInterest(
      id: 'poi_o4_west_esarj_opposite',
      name: 'Eşarj Fast Charging - Dilovası (İstanbul Yönü - KARŞI ŞERİT)',
      category: PoiCategory.evCharger,
      brandOrNetwork: 'Eşarj',
      location: LatLng(40.7820, 29.5410),
      roadBearing: 282.0,
      accessibleSide: 'right',
      chargerPowerKw: 120.0,
      socketType: 'CCS2',
      availableSockets: 2,
      totalSockets: 2,
    ),
    const PointOfInterest(
      id: 'poi_d200_po_1',
      name: 'Petrol Ofisi - Sivrihisar Tesisi (İzmir Yönü)',
      category: PoiCategory.fuel,
      brandOrNetwork: 'Petrol Ofisi',
      location: LatLng(39.4480, 31.5310),
      roadBearing: 250.0,
      accessibleSide: 'right',
    ),
    const PointOfInterest(
      id: 'poi_d200_voltrun_1',
      name: 'Voltrun EV Charging - Polatlı (İzmir Yönü)',
      category: PoiCategory.evCharger,
      brandOrNetwork: 'Voltrun',
      location: LatLng(39.5820, 32.1410),
      roadBearing: 252.0,
      chargerPowerKw: 60.0,
      socketType: 'CCS2',
      availableSockets: 2,
      totalSockets: 2,
    ),
    const PointOfInterest(
      id: 'poi_d100_bp_1',
      name: 'BP - Bostancı E-5 (Kocaeli Yönü)',
      category: PoiCategory.fuel,
      brandOrNetwork: 'BP',
      location: LatLng(40.9630, 29.1020),
      roadBearing: 115.0,
    ),
    const PointOfInterest(
      id: 'poi_d100_total_1',
      name: 'TotalEnergies - Maltepe E-5 (Kocaeli Yönü)',
      category: PoiCategory.fuel,
      brandOrNetwork: 'TotalEnergies',
      location: LatLng(40.9410, 29.1430),
      roadBearing: 118.0,
    ),
  ];

  static List<PointOfInterest> getFilteredPois({
    required bool isElectric,
    required List<String> selectedBrandsOrNetworks,
  }) {
    final bool isAllSelected = selectedBrandsOrNetworks.contains('Hepsi') ||
        selectedBrandsOrNetworks.contains('hepsi') ||
        selectedBrandsOrNetworks.isEmpty;

    return _turkeyPois.where((poi) {
      if (poi.category == PoiCategory.restArea) return true;

      if (isElectric) {
        if (poi.category != PoiCategory.evCharger) return false;
        if (isAllSelected) return true;
        return selectedBrandsOrNetworks.any((b) =>
            poi.brandOrNetwork.toLowerCase().contains(b.toLowerCase()) ||
            b.toLowerCase().contains(poi.brandOrNetwork.toLowerCase()));
      } else {
        if (poi.category != PoiCategory.fuel) return false;
        if (isAllSelected) return true;
        return selectedBrandsOrNetworks.any((b) =>
            poi.brandOrNetwork.toLowerCase().contains(b.toLowerCase()) ||
            b.toLowerCase().contains(poi.brandOrNetwork.toLowerCase()));
      }
    }).toList();
  }
}
