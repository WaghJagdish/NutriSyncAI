/**
 * NutriSync AI — Bottom Tab Navigator
 */

import React from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { View, Text, StyleSheet } from 'react-native';

import HomeScreen from '../screens/HomeScreen';
import ScanScreen from '../screens/ScanScreen';
import BioDashboardScreen from '../screens/BioDashboardScreen';
import MealLogScreen from '../screens/MealLogScreen';

const Tab = createBottomTabNavigator();

const COLORS = {
  bg: '#0D0D1A',
  tabBar: '#13132A',
  active: '#7C3AED',
  inactive: '#4A4A6A',
  border: '#1E1E3A',
};

function TabIcon({ emoji, label, focused }: { emoji: string; label: string; focused: boolean }) {
  return (
    <View style={styles.tabIcon}>
      <Text style={[styles.tabEmoji, focused && styles.tabEmojiActive]}>{emoji}</Text>
      <Text style={[styles.tabLabel, focused && styles.tabLabelActive]}>{label}</Text>
    </View>
  );
}

export default function AppNavigator() {
  return (
    <NavigationContainer>
      <Tab.Navigator
        screenOptions={{
          headerShown: false,
          tabBarStyle: {
            backgroundColor: COLORS.tabBar,
            borderTopColor: COLORS.border,
            borderTopWidth: 1,
            height: 72,
            paddingBottom: 8,
          },
          tabBarShowLabel: false,
        }}
      >
        <Tab.Screen
          name="Home"
          component={HomeScreen}
          options={{
            tabBarIcon: ({ focused }) => (
              <TabIcon emoji="🏠" label="Home" focused={focused} />
            ),
          }}
        />
        <Tab.Screen
          name="Scan"
          component={ScanScreen}
          options={{
            tabBarIcon: ({ focused }) => (
              <TabIcon emoji="📷" label="Scan" focused={focused} />
            ),
          }}
        />
        <Tab.Screen
          name="BioDashboard"
          component={BioDashboardScreen}
          options={{
            tabBarIcon: ({ focused }) => (
              <TabIcon emoji="💓" label="Bio" focused={focused} />
            ),
          }}
        />
        <Tab.Screen
          name="MealLog"
          component={MealLogScreen}
          options={{
            tabBarIcon: ({ focused }) => (
              <TabIcon emoji="📋" label="Meals" focused={focused} />
            ),
          }}
        />
      </Tab.Navigator>
    </NavigationContainer>
  );
}

const styles = StyleSheet.create({
  tabIcon: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingTop: 8,
  },
  tabEmoji: { fontSize: 22, opacity: 0.4 },
  tabEmojiActive: { opacity: 1 },
  tabLabel: { fontSize: 10, color: COLORS.inactive, marginTop: 2 },
  tabLabelActive: { color: COLORS.active, fontWeight: '600' },
});
