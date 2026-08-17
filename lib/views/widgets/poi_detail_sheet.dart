import 'package:flutter/material.dart';
import '../../models/poi.dart';

class PoiDetailSheet extends StatelessWidget {
  final PointOfInterest poi;
  final double realDrivingDistanceKm;

  const PoiDetailSheet({
    super.key,
    required this.poi,
    required this.realDrivingDistanceKm,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: const BoxDecoration(
        color: Color(0xFF1E293B),
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              CircleAvatar(
                backgroundColor: Colors.blueAccent.withValues(alpha: 0.2),
                child: Icon(
                  poi.category == PoiCategory.evCharger
                      ? Icons.ev_station
                      : (poi.category == PoiCategory.fuel ? Icons.local_gas_station : Icons.local_cafe),
                  color: Colors.blueAccent,
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      poi.name,
                      style: const TextStyle(color: Colors.white, fontSize: 16, fontWeight: FontWeight.bold),
                    ),
                    Text(
                      'Marka / Ağ: ${poi.brandOrNetwork}',
                      style: const TextStyle(color: Colors.white70, fontSize: 13),
                    ),
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
          Container(
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: const Color(0xFF0F172A),
              borderRadius: BorderRadius.circular(10),
            ),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                const Text('Gerçek Sürüş Mesafesi:', style: TextStyle(color: Colors.white70)),
                Text(
                  '${realDrivingDistanceKm.toStringAsFixed(1).replaceAll('.', ',')} km',
                  style: const TextStyle(color: Colors.greenAccent, fontWeight: FontWeight.bold, fontSize: 16),
                ),
              ],
            ),
          ),
          if (poi.category == PoiCategory.evCharger) ...[
            const SizedBox(height: 12),
            Row(
              children: [
                Chip(
                  label: Text('${poi.chargerPowerKw?.toInt() ?? 120} kW Güç'),
                  backgroundColor: Colors.blueAccent,
                  labelStyle: const TextStyle(color: Colors.white, fontWeight: FontWeight.bold),
                ),
                const SizedBox(width: 8),
                Chip(
                  label: Text(poi.socketType ?? 'CCS2 Fast'),
                  backgroundColor: const Color(0xFF334155),
                  labelStyle: const TextStyle(color: Colors.white70),
                ),
              ],
            ),
          ],
          if (poi.description != null) ...[
            const SizedBox(height: 12),
            Text(poi.description!, style: const TextStyle(color: Colors.white60, fontSize: 13)),
          ],
          const SizedBox(height: 20),
          SizedBox(
            width: double.infinity,
            height: 48,
            child: ElevatedButton(
              style: ElevatedButton.styleFrom(backgroundColor: Colors.blueAccent),
              onPressed: () => Navigator.pop(context),
              child: const Text('Anlaşıldı / Kapat', style: TextStyle(color: Colors.white, fontWeight: FontWeight.bold)),
            ),
          ),
        ],
      ),
    );
  }
}
