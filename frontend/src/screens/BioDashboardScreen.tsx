import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet, ScrollView, RefreshControl } from 'react-native';
import { getMetabolicState, MetabolicState } from '../api/client';

export default function BioDashboardScreen() {
  const [state, setState] = useState<MetabolicState | null>(null);
  const [refreshing, setRefreshing] = useState(false);

  const USER_ID = "00000000-0000-0000-0000-000000000000";

  const loadState = async () => {
    try {
      const response = await getMetabolicState(USER_ID);
      setState(response.data);
    } catch (err) {
      console.log('No bio state found or error');
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await loadState();
    setRefreshing(false);
  };

  useEffect(() => {
    loadState();
  }, []);

  return (
    <ScrollView 
      style={styles.container}
      refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor="#fff" />}
    >
      <Text style={styles.header}>Bio-Context 💓</Text>
      
      <View style={styles.card}>
        <Text style={styles.title}>Current Baseline</Text>
        <Text style={styles.value}>{state?.baseline_tag?.toUpperCase() || 'UNKNOWN'}</Text>
      </View>

      <View style={styles.row}>
        <View style={styles.metricCard}>
          <Text style={styles.metricLabel}>Sleep</Text>
          <Text style={styles.metricValue}>{state?.sleep_score || '--'}</Text>
        </View>
        <View style={styles.metricCard}>
          <Text style={styles.metricLabel}>HRV</Text>
          <Text style={styles.metricValue}>{state?.hrv || '--'}</Text>
        </View>
      </View>

      <View style={styles.row}>
        <View style={styles.metricCard}>
          <Text style={styles.metricLabel}>Steps</Text>
          <Text style={styles.metricValue}>{state?.steps || '--'}</Text>
        </View>
        <View style={styles.metricCard}>
          <Text style={styles.metricLabel}>Glucose</Text>
          <Text style={styles.metricValue}>{state?.glucose || '--'}</Text>
        </View>
      </View>
    </ScrollView>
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
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 20,
  },
  card: {
    backgroundColor: '#1E1E3A',
    padding: 20,
    borderRadius: 16,
    alignItems: 'center',
    marginBottom: 20,
  },
  title: {
    color: '#9CA3AF',
    marginBottom: 8,
  },
  value: {
    color: '#7C3AED',
    fontSize: 24,
    fontWeight: 'bold',
  },
  row: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 20,
  },
  metricCard: {
    backgroundColor: '#13132A',
    padding: 20,
    borderRadius: 16,
    flex: 0.48,
    borderWidth: 1,
    borderColor: '#2A2A4A',
  },
  metricLabel: {
    color: '#9CA3AF',
    marginBottom: 8,
  },
  metricValue: {
    color: '#fff',
    fontSize: 20,
    fontWeight: 'bold',
  },
});
