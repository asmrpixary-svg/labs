import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/vehicle_provider.dart';

class SettingsScreen extends StatelessWidget {
  const SettingsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final vehicleProvider = Provider.of<VehicleProvider>(context);
    final profile = vehicleProvider.profile;

    return Scaffold(
      backgroundColor: const Color(0xFF0F172A),
      appBar: AppBar(
        title: const Text('Ayarlar'),
        backgroundColor: const Color(0xFF1E293B),
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const Padding(
            padding: EdgeInsets.symmetric(vertical: 8.0, horizontal: 8.0),
            child: Text(
              'Sürüş & Bildirim Tercihleri',
              style: TextStyle(color: Colors.blueAccent, fontSize: 14, fontWeight: FontWeight.bold),
            ),
          ),
          Card(
            color: const Color(0xFF1E293B),
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
            child: Column(
              children: [
                SwitchListTile(
                  activeThumbColor: Colors.blueAccent,
                  title: const Text('İstasyon Bilgilendirmesi', style: TextStyle(color: Colors.white)),
                  subtitle: Text(
                    'Uzun süredir girmeyince uyar (${profile.reminderThresholdKm.toInt()} km)',
                    style: const TextStyle(color: Colors.white60, fontSize: 12),
                  ),
                  value: profile.isStationReminderEnabled,
                  onChanged: (val) {
                    vehicleProvider.toggleStationReminder(val);
                  },
                ),
                const Divider(color: Colors.white12, height: 1),
                SwitchListTile(
                  activeThumbColor: Colors.blueAccent,
                  title: const Text('Akıllı Mola Sistemi', style: TextStyle(color: Colors.white)),
                  subtitle: const Text(
                    'Uzun sürüşlerde mola tesislerini öner',
                    style: TextStyle(color: Colors.white60, fontSize: 12),
                  ),
                  value: profile.isSmartBreakEnabled,
                  onChanged: (val) {
                    vehicleProvider.toggleSmartBreak(val);
                  },
                ),
              ],
            ),
          ),
          const SizedBox(height: 20),
          const Padding(
            padding: EdgeInsets.symmetric(vertical: 8.0, horizontal: 8.0),
            child: Text(
              'Mesafe Eşikleri',
              style: TextStyle(color: Colors.blueAccent, fontSize: 14, fontWeight: FontWeight.bold),
            ),
          ),
          Card(
            color: const Color(0xFF1E293B),
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
            child: Padding(
              padding: const EdgeInsets.all(16.0),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      const Text(
                        'İstasyon Uyarı Eşiği:',
                        style: TextStyle(color: Colors.white, fontSize: 14),
                      ),
                      Text(
                        '${profile.reminderThresholdKm.toInt()} km',
                        style: const TextStyle(color: Colors.blueAccent, fontWeight: FontWeight.bold, fontSize: 16),
                      ),
                    ],
                  ),
                  Slider(
                    value: profile.reminderThresholdKm,
                    min: 50,
                    max: 800,
                    divisions: 15,
                    activeColor: Colors.blueAccent,
                    inactiveColor: Colors.white12,
                    onChanged: (val) {
                      vehicleProvider.setReminderThreshold(val);
                    },
                  ),
                  const Text(
                    'Varsayılan: İçten yanmalı araçlarda 400 km, elektrikli araçlarda 200 km.',
                    style: TextStyle(color: Colors.white54, fontSize: 12),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 24),
          const Center(
            child: Text(
              'RouteMind v1.0.0 (Release Build)',
              style: TextStyle(color: Colors.white38, fontSize: 12),
            ),
          ),
        ],
      ),
    );
  }
}
