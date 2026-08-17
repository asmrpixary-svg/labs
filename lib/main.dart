import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'config/env_config.dart';
import 'providers/fuel_tracker_provider.dart';
import 'providers/navigation_provider.dart';
import 'providers/vehicle_provider.dart';
import 'services/osrm_service.dart';
import 'services/storage_service.dart';
import 'services/weather_service.dart';
import 'views/splash_screen.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final prefs = await SharedPreferences.getInstance();
  final storageService = StorageService(prefs);

  runApp(
    MultiProvider(
      providers: [
        Provider<StorageService>.value(value: storageService),
        Provider<OsrmService>(create: (_) => OsrmService()),
        Provider<WeatherService>(create: (_) => WeatherService()),
        ChangeNotifierProvider<VehicleProvider>(
          create: (ctx) => VehicleProvider(ctx.read<StorageService>()),
        ),
        ChangeNotifierProvider<NavigationProvider>(
          create: (ctx) => NavigationProvider(
            ctx.read<OsrmService>(),
            ctx.read<WeatherService>(),
            ctx.read<StorageService>(),
          ),
        ),
        ChangeNotifierProvider<FuelTrackerProvider>(
          create: (ctx) => FuelTrackerProvider(ctx.read<StorageService>()),
        ),
      ],
      child: const RouteMindApp(),
    ),
  );
}

class RouteMindApp extends StatelessWidget {
  const RouteMindApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: EnvConfig.appName,
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        brightness: Brightness.dark,
        scaffoldBackgroundColor: const Color(0xFF0F172A),
        primarySwatch: Colors.blue,
        useMaterial3: true,
      ),
      home: const SplashScreen(),
    );
  }
}
