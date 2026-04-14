import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet, ActivityIndicator, TouchableOpacity } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { evaluateNudge, Nudge } from '../api/client';

export default function HomeScreen() {
  const [nudge, setNudge] = useState<Nudge | null>(null);
  const [loading, setLoading] = useState(true);

  // Mock UUID for now
  const USER_ID = "00000000-0000-0000-0000-000000000000";

  useEffect(() => {
    loadNudge();
  }, []);

  const loadNudge = async () => {
    try {
      const response = await evaluateNudge({ user_id: USER_ID, time_of_day: "morning" });
      setNudge(response.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <View style={styles.container}>
      <Text style={styles.header}>NutriSync AI 🥗</Text>
      
      <View style={styles.content}>
        {loading ? (
          <ActivityIndicator size="large" color="#7C3AED" />
        ) : (
          <LinearGradient
            colors={['#1E1E3A', '#13132A']}
            style={styles.card}
          >
            <Text style={styles.cardTitle}>Context Nudge</Text>
            <Text style={styles.cardMessage}>{nudge?.message || "Stay on track!"}</Text>
            {nudge?.urgency_level === 'high' && (
              <View style={styles.urgencyBadge}>
                <Text style={styles.urgencyText}>HIGH URGENCY</Text>
              </View>
            )}
            <TouchableOpacity style={styles.button} onPress={loadNudge}>
              <Text style={styles.buttonText}>Refresh</Text>
            </TouchableOpacity>
          </LinearGradient>
        )}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0D0D1A',
    padding: 20,
    paddingTop: 60,
  },
  header: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 20,
  },
  content: {
    flex: 1,
    justifyContent: 'center',
  },
  card: {
    padding: 24,
    borderRadius: 16,
    borderWidth: 1,
    borderColor: '#2A2A4A',
  },
  cardTitle: {
    color: '#A78BFA',
    fontSize: 14,
    fontWeight: '600',
    marginBottom: 12,
    textTransform: 'uppercase',
    letterSpacing: 1,
  },
  cardMessage: {
    color: '#fff',
    fontSize: 20,
    lineHeight: 28,
    marginBottom: 20,
  },
  urgencyBadge: {
    backgroundColor: 'rgba(239, 68, 68, 0.2)',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 8,
    alignSelf: 'flex-start',
    marginBottom: 20,
  },
  urgencyText: {
    color: '#EF4444',
    fontSize: 12,
    fontWeight: 'bold',
  },
  button: {
    backgroundColor: '#7C3AED',
    padding: 12,
    borderRadius: 8,
    alignItems: 'center',
  },
  buttonText: {
    color: '#fff',
    fontWeight: '600',
  },
});
