import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet, FlatList, ActivityIndicator } from 'react-native';
import { getMealHistory, MealLog } from '../api/client';

export default function MealLogScreen() {
  const [meals, setMeals] = useState<MealLog[]>([]);
  const [loading, setLoading] = useState(true);

  const USER_ID = "00000000-0000-0000-0000-000000000000";

  useEffect(() => {
    loadMeals();
  }, []);

  const loadMeals = async () => {
    try {
      const response = await getMealHistory(USER_ID);
      setMeals(response.data);
    } catch (err) {
      console.log('Error fetching history');
    } finally {
      setLoading(false);
    }
  };

  return (
    <View style={styles.container}>
      <Text style={styles.header}>Meal History 📋</Text>

      {loading ? (
        <ActivityIndicator color="#7C3AED" />
      ) : meals.length === 0 ? (
        <View style={styles.emptyState}>
          <Text style={styles.emptyText}>No meals logged yet. Start scanning!</Text>
        </View>
      ) : (
        <FlatList
          data={meals}
          keyExtractor={item => item.id}
          renderItem={({ item }) => (
            <View style={styles.logCard}>
              <Text style={styles.logTime}>{new Date(item.logged_at).toLocaleTimeString()}</Text>
              <Text style={styles.logQty}>{item.quantity_g}g</Text>
              {item.actual_impact && (
                <Text style={styles.impactBadge}>{item.actual_impact.replace('_', ' ').toUpperCase()}</Text>
              )}
            </View>
          )}
        />
      )}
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
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 20,
  },
  emptyState: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  emptyText: {
    color: '#666',
    fontSize: 16,
  },
  logCard: {
    backgroundColor: '#1E1E3A',
    padding: 16,
    borderRadius: 12,
    marginBottom: 12,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  logTime: {
    color: '#fff',
    fontSize: 16,
  },
  logQty: {
    color: '#A78BFA',
    fontWeight: 'bold',
  },
  impactBadge: {
    backgroundColor: '#374151',
    color: '#9CA3AF',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 4,
    fontSize: 10,
  },
});
