import React, { useState } from 'react';
import { View, Text, StyleSheet, ActivityIndicator, ScrollView } from 'react-native';
import { scanBarcode, ScanResult } from '../api/client';
import { AccessibleButton } from '../components/base/AccessibleButton';

export default function ScanScreen() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ScanResult | null>(null);

  const simulateScan = async () => {
    setLoading(true);
    setResult(null);
    try {
      // Simulate scanning an Open Food Facts barcode
      const response = await scanBarcode('0000000000000');
      setResult(response.data);
    } catch (err) {
      console.error('Scan Error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.contentContainer}>
      <Text style={styles.header} accessibilityRole="header">AR Menu Scanner 📷</Text>
      
      <View 
        style={styles.previewBox} 
        accessibilityLabel="Camera view area" 
        accessibilityRole="image"
      >
        <Text style={styles.previewText}>Camera Preview Placeholder</Text>
      </View>

      <AccessibleButton 
        onPress={simulateScan} 
        label="Simulate Barcode Scan" 
        loading={loading}
        hint="Triggers a mock barcode scan for development testing"
      />

      {result && (
        <View style={styles.resultBox} accessibilityLabel="Scan Results">
          <Text style={styles.resultTitle} accessibilityRole="text">
            Identified Food ({result.candidates.length}):
          </Text>
          {result.candidates.map((item, index) => (
            <View 
              key={item.id || index} 
              style={styles.itemRow}
              accessibilityLabel={`${item.name}, ${item.calories || 'unknown'} calories`}
            >
              <Text style={styles.itemName}>{item.name}</Text>
              <Text style={styles.itemCals}>{item.calories || '?'} kcal</Text>
            </View>
          ))}
        </View>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0A0A12',
  },
  contentContainer: {
    padding: 20,
    paddingTop: 60,
    paddingBottom: 40,
  },
  header: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#F8FAFC',
    marginBottom: 24,
    letterSpacing: 0.5,
  },
  previewBox: {
    height: 300,
    backgroundColor: '#000',
    borderRadius: 20,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 24,
    borderWidth: 1.5,
    borderColor: '#334155',
  },
  previewText: {
    color: '#64748B',
    fontSize: 16,
  },
  resultBox: {
    marginTop: 30,
    backgroundColor: '#1E293B',
    padding: 20,
    borderRadius: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 5,
  },
  resultTitle: {
    color: '#818CF8',
    fontSize: 14,
    marginBottom: 16,
    fontWeight: '700',
    textTransform: 'uppercase',
    letterSpacing: 1.2,
  },
  itemRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: '#334155',
  },
  itemName: { 
    color: '#F1F5F9', 
    fontSize: 17,
    fontWeight: '500',
  },
  itemCals: { 
    color: '#94A3B8',
    fontSize: 15,
  },
});
