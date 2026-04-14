import React, { useState } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ActivityIndicator } from 'react-native';
import { scanBarcode, ScanResult } from '../api/client';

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
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <View style={styles.container}>
      <Text style={styles.header}>AR Menu Scanner 📷</Text>
      
      <View style={styles.previewBox}>
        <Text style={styles.previewText}>Camera Preview Placeholder</Text>
      </View>

      <TouchableOpacity style={styles.scanBtn} onPress={simulateScan} disabled={loading}>
        {loading ? <ActivityIndicator color="#fff" /> : <Text style={styles.scanBtnText}>Simulate Barcode Scan</Text>}
      </TouchableOpacity>

      {result && (
        <View style={styles.resultBox}>
          <Text style={styles.resultTitle}>Identified Food:</Text>
          {result.candidates.map(item => (
            <View key={item.id} style={styles.itemRow}>
              <Text style={styles.itemName}>{item.name}</Text>
              <Text style={styles.itemCals}>{item.calories || '?'} kcal</Text>
            </View>
          ))}
        </View>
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
  previewBox: {
    flex: 1,
    backgroundColor: '#000',
    borderRadius: 16,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 20,
    borderWidth: 1,
    borderColor: '#2A2A4A',
  },
  previewText: {
    color: '#666',
  },
  scanBtn: {
    backgroundColor: '#10B981',
    padding: 16,
    borderRadius: 12,
    alignItems: 'center',
    marginBottom: 20,
  },
  scanBtnText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: 'bold',
  },
  resultBox: {
    backgroundColor: '#1E1E3A',
    padding: 16,
    borderRadius: 12,
  },
  resultTitle: {
    color: '#A78BFA',
    fontSize: 14,
    marginBottom: 10,
    fontWeight: '600',
  },
  itemRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    paddingVertical: 8,
    borderBottomWidth: 1,
    borderBottomColor: '#2A2A4A',
  },
  itemName: { color: '#fff', fontSize: 16 },
  itemCals: { color: '#9CA3AF' },
});
