import React, { useEffect, useState } from 'react';
import { SafeAreaView, ScrollView, Text, StyleSheet, ActivityIndicator, View } from 'react-native';
import api from '../api/client';
import Card from '../components/Card';

export default function ProgressScreen() {
  const [loading, setLoading] = useState(true);
  const [overview, setOverview] = useState(null);

  useEffect(() => {
    let active = true;
    api
      .get('/progress/overview/')
      .then((res) => {
        if (active) setOverview(res.data || null);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return (
      <SafeAreaView style={styles.safe}>
        <View style={styles.center}>
          <ActivityIndicator size="large" color="#10b981" />
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.safe}>
      <ScrollView contentContainerStyle={styles.content}>
        <Card>
          <Text style={styles.kpi}>XP total: {overview?.xp || 0}</Text>
          <Text style={styles.kpi}>Serie: {overview?.streak_days || 0} jours</Text>
          <Text style={styles.kpi}>Progression: {overview?.overall_progress || 0}%</Text>
        </Card>

        <Card style={{ gap: 10 }}>
          <Text style={styles.section}>Maitrise par matiere</Text>
          {(overview?.masteries || []).map((item) => (
            <View key={item.id} style={styles.row}>
              <Text style={styles.subject}>{item.subject_name}</Text>
              <Text style={styles.score}>{item.mastery_score}%</Text>
            </View>
          ))}
          {!overview?.masteries?.length && <Text style={styles.empty}>Aucune donnee pour le moment.</Text>}
        </Card>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: '#f8fafc' },
  center: { flex: 1, alignItems: 'center', justifyContent: 'center' },
  content: { padding: 16, gap: 12 },
  kpi: { fontSize: 16, fontWeight: '700', color: '#0f172a', marginBottom: 6 },
  section: { fontSize: 17, fontWeight: '800', color: '#0f172a' },
  row: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' },
  subject: { color: '#334155', flex: 1, paddingRight: 8 },
  score: { fontWeight: '700', color: '#0f172a' },
  empty: { color: '#64748b' },
});
