import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';
import '../providers/fuel_tracker_provider.dart';
import '../providers/vehicle_provider.dart';

class FuelTrackerScreen extends StatefulWidget {
  const FuelTrackerScreen({super.key});

  @override
  State<FuelTrackerScreen> createState() => _FuelTrackerScreenState();
}

class _FuelTrackerScreenState extends State<FuelTrackerScreen> {
  final _formKey = GlobalKey<FormState>();
  final _odometerController = TextEditingController();
  final _litersController = TextEditingController();
  final _costController = TextEditingController();
  final _stationController = TextEditingController();

  @override
  void dispose() {
    _odometerController.dispose();
    _litersController.dispose();
    _costController.dispose();
    _stationController.dispose();
    super.dispose();
  }

  void _showAddFuelDialog(BuildContext context, String currentFuelType) {
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: const Color(0xFF1E293B),
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      builder: (ctx) {
        return Padding(
          padding: EdgeInsets.only(
            bottom: MediaQuery.of(ctx).viewInsets.bottom + 20,
            left: 20,
            right: 20,
            top: 20,
          ),
          child: Form(
            key: _formKey,
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Yakıt / Şarj Kaydı Ekle',
                  style: TextStyle(color: Colors.white, fontSize: 18, fontWeight: FontWeight.bold),
                ),
                const SizedBox(height: 16),
                TextFormField(
                  controller: _odometerController,
                  keyboardType: TextInputType.number,
                  style: const TextStyle(color: Colors.white),
                  decoration: const InputDecoration(
                    labelText: 'Mevcut Araç Kilometresi (km)',
                    labelStyle: TextStyle(color: Colors.white70),
                    border: OutlineInputBorder(),
                  ),
                  validator: (v) => v == null || v.isEmpty ? 'Kilometre giriniz' : null,
                ),
                const SizedBox(height: 12),
                TextFormField(
                  controller: _litersController,
                  keyboardType: const TextInputType.numberWithOptions(decimal: true),
                  style: const TextStyle(color: Colors.white),
                  decoration: const InputDecoration(
                    labelText: 'Alınan Litre (L) / kWh',
                    labelStyle: TextStyle(color: Colors.white70),
                    border: OutlineInputBorder(),
                  ),
                  validator: (v) => v == null || v.isEmpty ? 'Miktar giriniz' : null,
                ),
                const SizedBox(height: 12),
                TextFormField(
                  controller: _costController,
                  keyboardType: const TextInputType.numberWithOptions(decimal: true),
                  style: const TextStyle(color: Colors.white),
                  decoration: const InputDecoration(
                    labelText: 'Ödenen Toplam Tutar (TL)',
                    labelStyle: TextStyle(color: Colors.white70),
                    border: OutlineInputBorder(),
                  ),
                  validator: (v) => v == null || v.isEmpty ? 'Tutar giriniz' : null,
                ),
                const SizedBox(height: 12),
                TextFormField(
                  controller: _stationController,
                  style: const TextStyle(color: Colors.white),
                  decoration: const InputDecoration(
                    labelText: 'İstasyon Adı (İsteğe Bağlı)',
                    labelStyle: TextStyle(color: Colors.white70),
                    border: OutlineInputBorder(),
                  ),
                ),
                const SizedBox(height: 20),
                SizedBox(
                  width: double.infinity,
                  height: 48,
                  child: ElevatedButton(
                    style: ElevatedButton.styleFrom(backgroundColor: Colors.blueAccent),
                    onPressed: () {
                      if (_formKey.currentState!.validate()) {
                        final odo = double.parse(_odometerController.text.replaceAll(',', '.'));
                        final liters = double.parse(_litersController.text.replaceAll(',', '.'));
                        final cost = double.parse(_costController.text.replaceAll(',', '.'));

                        Provider.of<FuelTrackerProvider>(context, listen: false).addLog(
                          odometerKm: odo,
                          liters: liters,
                          totalCostTl: cost,
                          fuelType: currentFuelType,
                          stationName: _stationController.text.isNotEmpty ? _stationController.text : null,
                        );

                        _odometerController.clear();
                        _litersController.clear();
                        _costController.clear();
                        _stationController.clear();

                        Navigator.pop(ctx);
                      }
                    },
                    child: const Text('Kaydet', style: TextStyle(color: Colors.white, fontWeight: FontWeight.bold)),
                  ),
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    final tracker = Provider.of<FuelTrackerProvider>(context);
    final vehicleProvider = Provider.of<VehicleProvider>(context);
    final stats = tracker.stats;
    final currencyFormatter = NumberFormat.currency(locale: 'tr_TR', symbol: 'TL');

    return Scaffold(
      backgroundColor: const Color(0xFF0F172A),
      appBar: AppBar(
        title: const Text('Yakıt & Tüketim Takibi'),
        backgroundColor: const Color(0xFF1E293B),
      ),
      floatingActionButton: FloatingActionButton.extended(
        backgroundColor: Colors.blueAccent,
        onPressed: () => _showAddFuelDialog(context, vehicleProvider.vehicleType.label),
        icon: const Icon(Icons.add_road),
        label: const Text('Yakıt Ekle', style: TextStyle(fontWeight: FontWeight.bold)),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            GridView.count(
              crossAxisCount: 2,
              crossAxisSpacing: 12,
              mainAxisSpacing: 12,
              shrinkWrap: true,
              childAspectRatio: 1.5,
              physics: const NeverScrollableScrollPhysics(),
              children: [
                _buildStatCard(
                  title: 'Ortalama Tüketim',
                  value: '${stats.averageLitersPer100Km.toStringAsFixed(1).replaceAll('.', ',')} L/100 km',
                  icon: Icons.speed,
                  color: Colors.amber,
                ),
                _buildStatCard(
                  title: '100 km Maliyeti',
                  value: currencyFormatter.format(stats.costPer100KmTl),
                  icon: Icons.payments_outlined,
                  color: Colors.lightGreenAccent,
                ),
                _buildStatCard(
                  title: 'Kilometre Başına',
                  value: '${stats.costPerKmTl.toStringAsFixed(2).replaceAll('.', ',')} TL/km',
                  icon: Icons.route,
                  color: Colors.cyanAccent,
                ),
                _buildStatCard(
                  title: 'Toplam Harcama',
                  value: currencyFormatter.format(stats.totalCostTl),
                  icon: Icons.account_balance_wallet,
                  color: Colors.orangeAccent,
                ),
              ],
            ),
            const SizedBox(height: 24),
            const Text(
              'Geçmiş Yakıt Kayıtları',
              style: TextStyle(color: Colors.white, fontSize: 18, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 12),
            if (tracker.logs.isEmpty)
              Container(
                width: double.infinity,
                padding: const EdgeInsets.all(24),
                decoration: BoxDecoration(
                  color: const Color(0xFF1E293B),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: const Text(
                  'Henüz yakıt kaydı eklenmedi. "Yakıt Ekle" butonu ile ilk kaydınızı girebilirsiniz.',
                  textAlign: TextAlign.center,
                  style: TextStyle(color: Colors.white60),
                ),
              )
            else
              ListView.builder(
                shrinkWrap: true,
                physics: const NeverScrollableScrollPhysics(),
                itemCount: tracker.logs.length,
                itemBuilder: (context, index) {
                  final log = tracker.logs[index];
                  final dateStr = DateFormat('dd.MM.yyyy HH:mm').format(log.date);

                  return Card(
                    color: const Color(0xFF1E293B),
                    margin: const EdgeInsets.only(bottom: 10),
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                    child: ListTile(
                      leading: const CircleAvatar(
                        backgroundColor: Colors.blueAccent,
                        child: Icon(Icons.local_gas_station, color: Colors.white),
                      ),
                      title: Text(
                        '${log.liters.toStringAsFixed(1)} L - ${currencyFormatter.format(log.totalCostTl)}',
                        style: const TextStyle(color: Colors.white, fontWeight: FontWeight.bold),
                      ),
                      subtitle: Text(
                        '${log.odometerKm.toInt()} km • ${log.stationName ?? "İstasyon Belirtilmedi"}\n$dateStr',
                        style: const TextStyle(color: Colors.white60, fontSize: 12),
                      ),
                      trailing: IconButton(
                        icon: const Icon(Icons.delete_outline, color: Colors.redAccent),
                        onPressed: () {
                          tracker.deleteLog(log.id);
                        },
                      ),
                    ),
                  );
                },
              ),
          ],
        ),
      ),
    );
  }

  Widget _buildStatCard({
    required String title,
    required String value,
    required IconData icon,
    required Color color,
  }) {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: const Color(0xFF1E293B),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: color.withValues(alpha: 0.3)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Row(
            children: [
              Icon(icon, color: color, size: 20),
              const SizedBox(width: 6),
              Expanded(
                child: Text(
                  title,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: const TextStyle(color: Colors.white70, fontSize: 12),
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          Text(
            value,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: const TextStyle(color: Colors.white, fontSize: 16, fontWeight: FontWeight.bold),
          ),
        ],
      ),
    );
  }
}
