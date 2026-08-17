class FuelLog {
  final String id;
  final double odometerKm;
  final double liters;
  final double totalCostTl;
  final String fuelType;
  final String? stationName;
  final DateTime date;

  const FuelLog({
    required this.id,
    required this.odometerKm,
    required this.liters,
    required this.totalCostTl,
    required this.fuelType,
    this.stationName,
    required this.date,
  });

  double get pricePerLiter => liters > 0 ? totalCostTl / liters : 0.0;

  Map<String, dynamic> toJson() => {
        'id': id,
        'odometerKm': odometerKm,
        'liters': liters,
        'totalCostTl': totalCostTl,
        'fuelType': fuelType,
        'stationName': stationName,
        'date': date.toIso8601String(),
      };

  factory FuelLog.fromJson(Map<String, dynamic> json) => FuelLog(
        id: json['id'],
        odometerKm: (json['odometerKm'] as num).toDouble(),
        liters: (json['liters'] as num).toDouble(),
        totalCostTl: (json['totalCostTl'] as num).toDouble(),
        fuelType: json['fuelType'] ?? 'Benzin',
        stationName: json['stationName'],
        date: DateTime.parse(json['date']),
      );
}

class FuelStats {
  final double totalCostTl;
  final double totalLiters;
  final double averageLitersPer100Km;
  final double costPerKmTl;
  final double costPer100KmTl;

  const FuelStats({
    required this.totalCostTl,
    required this.totalLiters,
    required this.averageLitersPer100Km,
    required this.costPerKmTl,
    required this.costPer100KmTl,
  });

  factory FuelStats.fromLogs(List<FuelLog> logs) {
    if (logs.isEmpty) {
      return const FuelStats(
        totalCostTl: 0,
        totalLiters: 0,
        averageLitersPer100Km: 0,
        costPerKmTl: 0,
        costPer100KmTl: 0,
      );
    }

    final sorted = List<FuelLog>.from(logs)..sort((a, b) => a.odometerKm.compareTo(b.odometerKm));

    double totalCost = 0.0;
    double totalLiters = 0.0;

    for (var log in sorted) {
      totalCost += log.totalCostTl;
      totalLiters += log.liters;
    }

    if (sorted.length < 2) {
      double avgPrice = totalLiters > 0 ? totalCost / totalLiters : 0;
      return FuelStats(
        totalCostTl: totalCost,
        totalLiters: totalLiters,
        averageLitersPer100Km: 7.0,
        costPerKmTl: (7.0 / 100.0) * avgPrice,
        costPer100KmTl: 7.0 * avgPrice,
      );
    }

    double totalDistance = sorted.last.odometerKm - sorted.first.odometerKm;
    if (totalDistance <= 0) {
      return FuelStats(
        totalCostTl: totalCost,
        totalLiters: totalLiters,
        averageLitersPer100Km: 0,
        costPerKmTl: 0,
        costPer100KmTl: 0,
      );
    }

    double consumedLiters = totalLiters - sorted.first.liters;
    if (consumedLiters <= 0) consumedLiters = totalLiters;

    double avgL100 = (consumedLiters / totalDistance) * 100.0;
    double costPerKm = totalCost / totalDistance;
    double costPer100Km = costPerKm * 100.0;

    return FuelStats(
      totalCostTl: totalCost,
      totalLiters: totalLiters,
      averageLitersPer100Km: avgL100,
      costPerKmTl: costPerKm,
      costPer100KmTl: costPer100Km,
    );
  }
}
