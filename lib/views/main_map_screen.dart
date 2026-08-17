import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../config/env_config.dart';
import '../models/poi.dart';
import '../providers/navigation_provider.dart';
import '../providers/vehicle_provider.dart';
import '../services/osrm_service.dart';
import 'fuel_tracker_screen.dart';
import 'settings_screen.dart';
import 'vehicle_profile_screen.dart';
import 'widgets/poi_detail_sheet.dart';
import 'widgets/smart_alert_banner.dart';
import 'widgets/turn_instruction_card.dart';

class MainMapScreen extends StatefulWidget {
  const MainMapScreen({super.key});

  @override
  State<MainMapScreen> createState() => _MainMapScreenState();
}

class _MainMapScreenState extends State<MainMapScreen> {
  final MapController _mapController = MapController();
  final TextEditingController _searchController = TextEditingController();
  List<SearchResultLocation> _searchResults = [];
  bool _isSearching = false;
  bool _hasCenteredInitialLocation = false;

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }

  void _onSearchQueryChanged(String query, OsrmService osrmService) async {
    if (query.trim().length < 3) {
      setState(() {
        _searchResults = [];
        _isSearching = false;
      });
      return;
    }

    setState(() => _isSearching = true);
    final results = await osrmService.searchDestination(query);
    if (mounted) {
      setState(() {
        _searchResults = results;
        _isSearching = false;
      });
    }
  }

  void _selectDestination(SearchResultLocation result) {
    final navProvider = Provider.of<NavigationProvider>(context, listen: false);
    final vehicleProvider = Provider.of<VehicleProvider>(context, listen: false);

    _searchController.text = result.displayName.split(',').first;
    setState(() => _searchResults = []);

    navProvider.calculateAndSetRoute(
      destination: result.location,
      destinationName: result.displayName,
      isElectric: vehicleProvider.isElectric,
      selectedBrands: vehicleProvider.activeBrandsOrNetworks,
      stationReminderThresholdKm: vehicleProvider.reminderThresholdKm,
    );

    _mapController.move(result.location, 13.0);
  }

  @override
  Widget build(BuildContext context) {
    final navProvider = Provider.of<NavigationProvider>(context);
    final osrmService = Provider.of<OsrmService>(context, listen: false);

    if (navProvider.isLocationInitialized && !_hasCenteredInitialLocation) {
      _hasCenteredInitialLocation = true;
      WidgetsBinding.instance.addPostFrameCallback((_) {
        _mapController.move(navProvider.currentLocation, 14.0);
      });
    }

    final activeRoute = navProvider.activeRoute;

    String etaTimeString = '--:--';
    if (activeRoute != null) {
      final now = DateTime.now();
      final arrivalTime = now.add(Duration(minutes: activeRoute.durationMinutes.round()));
      etaTimeString = DateFormat('HH:mm').format(arrivalTime);
    }

    return Scaffold(
      backgroundColor: const Color(0xFF0F172A),
      body: Stack(
        children: [
          FlutterMap(
            mapController: _mapController,
            options: MapOptions(
              initialCenter: navProvider.currentLocation,
              initialZoom: 13.0,
            ),
            children: [
              TileLayer(
                urlTemplate: EnvConfig.mapTileUrl,
                userAgentPackageName: 'com.routemind.app',
              ),
              if (activeRoute != null && activeRoute.polylinePoints.isNotEmpty)
                PolylineLayer(
                  polylines: [
                    Polyline(
                      points: activeRoute.polylinePoints,
                      strokeWidth: 5.0,
                      color: Colors.blueAccent,
                    ),
                  ],
                ),
              MarkerLayer(
                markers: [
                  Marker(
                    point: navProvider.currentLocation,
                    width: 44,
                    height: 44,
                    child: Container(
                      decoration: BoxDecoration(
                        color: Colors.blueAccent,
                        shape: BoxShape.circle,
                        border: Border.all(color: Colors.white, width: 3),
                        boxShadow: const [BoxShadow(color: Colors.black38, blurRadius: 6)],
                      ),
                      child: const Icon(Icons.navigation, color: Colors.white, size: 22),
                    ),
                  ),
                  ...navProvider.directionalPois.map((directionalPoi) {
                    final poi = directionalPoi.poi;
                    Color markerColor = Colors.orangeAccent;
                    IconData iconData = Icons.local_gas_station;

                    if (poi.category == PoiCategory.evCharger) {
                      markerColor = Colors.greenAccent;
                      iconData = Icons.ev_station;
                    } else if (poi.category == PoiCategory.restArea) {
                      markerColor = Colors.purpleAccent;
                      iconData = Icons.local_cafe;
                    }

                    return Marker(
                      point: poi.location,
                      width: 36,
                      height: 36,
                      child: GestureDetector(
                        onTap: () {
                          showModalBottomSheet(
                            context: context,
                            backgroundColor: Colors.transparent,
                            builder: (_) => PoiDetailSheet(
                              poi: poi,
                              realDrivingDistanceKm: directionalPoi.realDrivingDistanceKm,
                            ),
                          );
                        },
                        child: Container(
                          decoration: BoxDecoration(
                            color: markerColor,
                            shape: BoxShape.circle,
                            border: Border.all(color: Colors.white, width: 2),
                          ),
                          child: Icon(iconData, color: Colors.black87, size: 18),
                        ),
                      ),
                    );
                  }),
                ],
              ),
            ],
          ),

          SafeArea(
            child: Padding(
              padding: const EdgeInsets.all(16.0),
              child: Column(
                children: [
                  Container(
                    decoration: BoxDecoration(
                      color: const Color(0xFF1E293B).withValues(alpha: 0.95),
                      borderRadius: BorderRadius.circular(16),
                      boxShadow: const [BoxShadow(color: Colors.black26, blurRadius: 8)],
                    ),
                    child: Row(
                      children: [
                        IconButton(
                          icon: const Icon(Icons.directions_car, color: Colors.blueAccent),
                          onPressed: () {
                            Navigator.push(
                              context,
                              MaterialPageRoute(builder: (_) => const VehicleProfileScreen()),
                            );
                          },
                        ),
                        Expanded(
                          child: TextField(
                            controller: _searchController,
                            style: const TextStyle(color: Colors.white),
                            decoration: InputDecoration(
                              hintText: 'Türkiye\'de hedef arayın (örn. Ankara, Bolu)...',
                              hintStyle: const TextStyle(color: Colors.white54, fontSize: 13),
                              border: InputBorder.none,
                              suffixIcon: _isSearching
                                  ? const Padding(
                                      padding: EdgeInsets.all(12.0),
                                      child: CircularProgressIndicator(strokeWidth: 2),
                                    )
                                  : null,
                            ),
                            onChanged: (q) => _onSearchQueryChanged(q, osrmService),
                          ),
                        ),
                        IconButton(
                          icon: const Icon(Icons.local_gas_station_outlined, color: Colors.amber),
                          onPressed: () {
                            Navigator.push(
                              context,
                              MaterialPageRoute(builder: (_) => const FuelTrackerScreen()),
                            );
                          },
                        ),
                        IconButton(
                          icon: const Icon(Icons.settings, color: Colors.white70),
                          onPressed: () {
                            Navigator.push(
                              context,
                              MaterialPageRoute(builder: (_) => const SettingsScreen()),
                            );
                          },
                        ),
                      ],
                    ),
                  ),

                  if (_searchResults.isNotEmpty)
                    Container(
                      margin: const EdgeInsets.only(top: 8),
                      decoration: BoxDecoration(
                        color: const Color(0xFF1E293B),
                        borderRadius: BorderRadius.circular(12),
                      ),
                      child: ListView.builder(
                        shrinkWrap: true,
                        itemCount: _searchResults.length,
                        itemBuilder: (context, index) {
                          final item = _searchResults[index];
                          return ListTile(
                            leading: const Icon(Icons.location_on, color: Colors.blueAccent),
                            title: Text(
                              item.displayName,
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: const TextStyle(color: Colors.white, fontSize: 14),
                            ),
                            onTap: () => _selectDestination(item),
                          );
                        },
                      ),
                    ),

                  const SizedBox(height: 12),

                  if (activeRoute != null)
                    TurnInstructionCard(
                      currentStep: activeRoute.steps.isNotEmpty ? activeRoute.steps.first : null,
                      totalDistanceKm: activeRoute.distanceKm,
                      totalDurationMinutes: activeRoute.durationMinutes,
                    ),
                ],
              ),
            ),
          ),

          Positioned(
            left: 0,
            right: 0,
            bottom: activeRoute != null ? 120 : 80,
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                if (navProvider.trafficTrendAlert != null)
                  SmartAlertBanner(
                    title: 'TRAFİK UYARISI',
                    message: navProvider.trafficTrendAlert!.message,
                    icon: Icons.traffic,
                    iconColor: Colors.redAccent,
                    secondaryButtonText: 'Kapat',
                    onSecondaryPressed: () => navProvider.dismissTrafficAlert(),
                  ),

                if (navProvider.routeWeatherAlerts.isNotEmpty)
                  SmartAlertBanner(
                    title: 'ROTA HAVA DURUMU',
                    message: navProvider.routeWeatherAlerts.first.userFriendlyAlertMessage,
                    icon: Icons.cloud_outlined,
                    iconColor: Colors.lightBlueAccent,
                  ),

                if (navProvider.smartBreakAlert != null)
                  SmartAlertBanner(
                    title: 'AKILLI MOLA ÖNERİSİ',
                    message: navProvider.smartBreakAlert!.message,
                    icon: Icons.coffee,
                    iconColor: Colors.purpleAccent,
                    primaryButtonText: 'GÖSTER',
                    onPrimaryPressed: () {
                      _mapController.move(navProvider.smartBreakAlert!.restPoi.location, 14.0);
                    },
                    secondaryButtonText: 'PAS GEÇ',
                    onSecondaryPressed: () {
                      navProvider.dismissSmartBreak(navProvider.smartBreakAlert!.restPoi.id);
                    },
                  ),

                if (navProvider.stationReminderAlert != null)
                  SmartAlertBanner(
                    title: 'İSTASYON BİLGİLENDİRME',
                    message: navProvider.stationReminderAlert!.message,
                    icon: Icons.local_gas_station,
                    iconColor: Colors.amber,
                    primaryButtonText: 'İSTASYONU GÖSTER',
                    onPrimaryPressed: () {
                      _mapController.move(navProvider.stationReminderAlert!.firstStation.location, 14.0);
                    },
                    secondaryButtonText: 'PAS GEÇ',
                    onSecondaryPressed: () {
                      navProvider.dismissStationReminder(navProvider.stationReminderAlert!.firstStation.id);
                    },
                  ),
              ],
            ),
          ),

          Positioned(
            left: 16,
            right: 16,
            bottom: 20,
            child: activeRoute != null
                ? Container(
                    padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                    decoration: BoxDecoration(
                      color: const Color(0xFF1E293B).withValues(alpha: 0.95),
                      borderRadius: BorderRadius.circular(16),
                      border: Border.all(color: Colors.blueAccent.withValues(alpha: 0.4)),
                      boxShadow: const [BoxShadow(color: Colors.black38, blurRadius: 10)],
                    ),
                    child: Row(
                      children: [
                        Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            const Text('Tahmini Varış', style: TextStyle(color: Colors.white54, fontSize: 11)),
                            Text(
                              etaTimeString,
                              style: const TextStyle(color: Colors.greenAccent, fontSize: 22, fontWeight: FontWeight.bold),
                            ),
                          ],
                        ),
                        const SizedBox(width: 20),
                        Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            const Text('Mesafe / Süre', style: TextStyle(color: Colors.white54, fontSize: 11)),
                            Text(
                              '${activeRoute.distanceKm.toStringAsFixed(1).replaceAll('.', ',')} km • ~${activeRoute.durationMinutes.toInt()} dk',
                              style: const TextStyle(color: Colors.white, fontSize: 15, fontWeight: FontWeight.bold),
                            ),
                          ],
                        ),
                        const Spacer(),
                        ElevatedButton.icon(
                          style: ElevatedButton.styleFrom(
                            backgroundColor: Colors.redAccent,
                            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
                          ),
                          onPressed: () => navProvider.cancelNavigation(),
                          icon: const Icon(Icons.close, color: Colors.white, size: 18),
                          label: const Text('Bitir', style: TextStyle(color: Colors.white, fontWeight: FontWeight.bold)),
                        ),
                      ],
                    ),
                  )
                : Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Container(
                        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
                        decoration: BoxDecoration(
                          color: const Color(0xFF1E293B).withValues(alpha: 0.9),
                          borderRadius: BorderRadius.circular(12),
                          border: Border.all(color: Colors.blueAccent.withValues(alpha: 0.3)),
                        ),
                        child: Row(
                          children: [
                            const Icon(Icons.speed, color: Colors.blueAccent, size: 20),
                            const SizedBox(width: 8),
                            Text(
                              '${navProvider.currentSpeedKmH.toInt()} km/h',
                              style: const TextStyle(color: Colors.white, fontWeight: FontWeight.bold, fontSize: 15),
                            ),
                          ],
                        ),
                      ),
                      FloatingActionButton.small(
                        heroTag: 'recenter_btn',
                        backgroundColor: const Color(0xFF1E293B),
                        onPressed: () {
                          _mapController.move(navProvider.currentLocation, 15.0);
                        },
                        child: const Icon(Icons.my_location, color: Colors.blueAccent),
                      ),
                    ],
                  ),
          ),
        ],
      ),
    );
  }
}
