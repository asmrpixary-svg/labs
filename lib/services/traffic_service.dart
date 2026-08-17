enum TrafficTrendState {
  normal('Normal Trafik Flow'),
  slowingDown('Trafik Yavaşlıyor'),
  heavy('Yoğun Trafik / Dur-Kalk');

  final String label;
  const TrafficTrendState(this.label);
}

class SpeedSample {
  final DateTime timestamp;
  final double speedKmH;

  SpeedSample(this.timestamp, this.speedKmH);
}

class TrafficTrendAlert {
  final TrafficTrendState state;
  final double distanceAheadKm;
  final double currentSpeedKmH;
  final double previousSpeedKmH;
  final String message;
  final bool isDemoMode;

  TrafficTrendAlert({
    required this.state,
    required this.distanceAheadKm,
    required this.currentSpeedKmH,
    required this.previousSpeedKmH,
    required this.message,
    this.isDemoMode = false,
  });
}

class TrafficService {
  static TrafficTrendAlert? detectTrafficTrend({
    required List<SpeedSample> historicalSpeedSamples,
    required double distanceAheadKm,
    bool forceDemo = false,
  }) {
    if (forceDemo) {
      return TrafficTrendAlert(
        state: TrafficTrendState.slowingDown,
        distanceAheadKm: 2.4,
        currentSpeedKmH: 30.0,
        previousSpeedKmH: 70.0,
        message: '2,4 km ileride trafik yoğunluğu artıyor. (DEMO MODU)',
        isDemoMode: true,
      );
    }

    if (historicalSpeedSamples.length < 3) {
      return null;
    }

    final sorted = List<SpeedSample>.from(historicalSpeedSamples)..sort((a, b) => a.timestamp.compareTo(b.timestamp));

    final oldest = sorted.first;
    final latest = sorted.last;

    final double speedDrop = oldest.speedKmH - latest.speedKmH;

    if (oldest.speedKmH >= 60.0 && latest.speedKmH <= 35.0 && speedDrop >= 25.0) {
      return TrafficTrendAlert(
        state: TrafficTrendState.slowingDown,
        distanceAheadKm: distanceAheadKm,
        currentSpeedKmH: latest.speedKmH,
        previousSpeedKmH: oldest.speedKmH,
        message: '${distanceAheadKm.toStringAsFixed(1).replaceAll('.', ',')} km ileride trafik yoğunluğu artıyor.',
        isDemoMode: false,
      );
    }

    return null;
  }
}
