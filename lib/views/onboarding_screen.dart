import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../models/vehicle_profile.dart';
import '../providers/vehicle_provider.dart';
import 'main_map_screen.dart';

class OnboardingScreen extends StatefulWidget {
  const OnboardingScreen({super.key});

  @override
  State<OnboardingScreen> createState() => _OnboardingScreenState();
}

class _OnboardingScreenState extends State<OnboardingScreen> {
  VehicleType _selectedType = VehicleType.benzin;

  final List<String> _iceBrands = ['Shell', 'OPET', 'Petrol Ofisi', 'TotalEnergies', 'BP', 'Diğerleri'];
  final List<String> _evNetworks = ['ZES', 'Eşarj', 'Trugo', 'Voltrun', 'Diğerleri'];

  Set<String> _selectedFuelBrands = {'Hepsi'};
  Set<String> _selectedEvNetworks = {'Hepsi'};

  void _toggleBrand(String brand) {
    setState(() {
      if (brand == 'Hepsi') {
        _selectedFuelBrands = {'Hepsi'};
      } else {
        _selectedFuelBrands.remove('Hepsi');
        if (_selectedFuelBrands.contains(brand)) {
          _selectedFuelBrands.remove(brand);
          if (_selectedFuelBrands.isEmpty) _selectedFuelBrands.add('Hepsi');
        } else {
          _selectedFuelBrands.add(brand);
        }
      }
    });
  }

  void _toggleEvNetwork(String network) {
    setState(() {
      if (network == 'Hepsi') {
        _selectedEvNetworks = {'Hepsi'};
      } else {
        _selectedEvNetworks.remove('Hepsi');
        if (_selectedEvNetworks.contains(network)) {
          _selectedEvNetworks.remove(network);
          if (_selectedEvNetworks.isEmpty) _selectedEvNetworks.add('Hepsi');
        } else {
          _selectedEvNetworks.add(network);
        }
      }
    });
  }

  Future<void> _completeOnboarding() async {
    final vehicleProvider = Provider.of<VehicleProvider>(context, listen: false);

    double defaultThreshold = _selectedType.isElectricCapable ? 200.0 : 400.0;

    final profile = VehicleProfile(
      id: 'user_vehicle_1',
      name: 'Aracım (${_selectedType.label})',
      type: _selectedType,
      selectedFuelBrands: _selectedFuelBrands.toList(),
      selectedEvNetworks: _selectedEvNetworks.toList(),
      reminderThresholdKm: defaultThreshold,
      isStationReminderEnabled: true,
      isSmartBreakEnabled: true,
    );

    await vehicleProvider.updateVehicleProfile(profile);

    if (!mounted) return;
    Navigator.of(context).pushReplacement(
      MaterialPageRoute(builder: (_) => const MainMapScreen()),
    );
  }

  @override
  Widget build(BuildContext context) {
    bool isElectric = _selectedType.isElectricCapable;

    return Scaffold(
      backgroundColor: const Color(0xFF0F172A),
      appBar: AppBar(
        title: const Text('RouteMind Kurulum'),
        backgroundColor: const Color(0xFF1E293B),
        elevation: 0,
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(20.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text(
                'Araç Tipinizi Seçin',
                style: TextStyle(color: Colors.white, fontSize: 20, fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 12),
              Wrap(
                spacing: 10,
                runSpacing: 10,
                children: VehicleType.values.map((type) {
                  final isSelected = _selectedType == type;
                  return ChoiceChip(
                    label: Text(type.label),
                    selected: isSelected,
                    selectedColor: Colors.blueAccent,
                    backgroundColor: const Color(0xFF1E293B),
                    labelStyle: TextStyle(
                      color: isSelected ? Colors.white : Colors.white70,
                      fontWeight: isSelected ? FontWeight.bold : FontWeight.normal,
                    ),
                    onSelected: (selected) {
                      if (selected) {
                        setState(() {
                          _selectedType = type;
                        });
                      }
                    },
                  );
                }).toList(),
              ),
              const SizedBox(height: 32),
              if (!isElectric) ...[
                const Text(
                  'Favori Yakıt İstasyonları',
                  style: TextStyle(color: Colors.white, fontSize: 18, fontWeight: FontWeight.bold),
                ),
                const Text(
                  'Sadece seçtiğiniz veya güzergâhınızdaki tüm markalar gösterilir.',
                  style: TextStyle(color: Colors.white60, fontSize: 12),
                ),
                const SizedBox(height: 12),
                FilterChip(
                  label: const Text('Hepsi'),
                  selected: _selectedFuelBrands.contains('Hepsi'),
                  selectedColor: Colors.blueAccent,
                  backgroundColor: const Color(0xFF1E293B),
                  labelStyle: const TextStyle(color: Colors.white),
                  onSelected: (_) => _toggleBrand('Hepsi'),
                ),
                const SizedBox(height: 8),
                Wrap(
                  spacing: 10,
                  runSpacing: 10,
                  children: _iceBrands.map((brand) {
                    final isSelected = _selectedFuelBrands.contains(brand);
                    return FilterChip(
                      label: Text(brand),
                      selected: isSelected,
                      selectedColor: Colors.blueAccent,
                      backgroundColor: const Color(0xFF1E293B),
                      labelStyle: TextStyle(color: isSelected ? Colors.white : Colors.white70),
                      onSelected: (_) => _toggleBrand(brand),
                    );
                  }).toList(),
                ),
              ] else ...[
                const Text(
                  'Tercih Edilen Şarj Ağları (EPDK Şarj@TR Uyumlu)',
                  style: TextStyle(color: Colors.white, fontSize: 18, fontWeight: FontWeight.bold),
                ),
                const Text(
                  'Sadece seçilen şarj operatörleri gösterilecektir.',
                  style: TextStyle(color: Colors.white60, fontSize: 12),
                ),
                const SizedBox(height: 12),
                FilterChip(
                  label: const Text('Hepsi'),
                  selected: _selectedEvNetworks.contains('Hepsi'),
                  selectedColor: Colors.blueAccent,
                  backgroundColor: const Color(0xFF1E293B),
                  labelStyle: const TextStyle(color: Colors.white),
                  onSelected: (_) => _toggleEvNetwork('Hepsi'),
                ),
                const SizedBox(height: 8),
                Wrap(
                  spacing: 10,
                  runSpacing: 10,
                  children: _evNetworks.map((net) {
                    final isSelected = _selectedEvNetworks.contains(net);
                    return FilterChip(
                      label: Text(net),
                      selected: isSelected,
                      selectedColor: Colors.blueAccent,
                      backgroundColor: const Color(0xFF1E293B),
                      labelStyle: TextStyle(color: isSelected ? Colors.white : Colors.white70),
                      onSelected: (_) => _toggleEvNetwork(net),
                    );
                  }).toList(),
                ),
              ],
              const SizedBox(height: 48),
              SizedBox(
                width: double.infinity,
                height: 52,
                child: ElevatedButton(
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.blueAccent,
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                  ),
                  onPressed: _completeOnboarding,
                  child: const Text(
                    'Başla ve Navigasyona Geç',
                    style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: Colors.white),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
