import React from 'react';
import { SafeAreaView, View, Text, StyleSheet } from 'react-native';
import Button from '../components/Button';
import Card from '../components/Card';
import { useAuth } from '../auth/AuthContext';

export default function DashboardScreen({ navigation }) {
  const { user, logout } = useAuth();

  return (
    <SafeAreaView style={styles.safe}>
      <View style={styles.container}>
        <Text style={styles.title}>Bonjour {user?.username || 'eleve'} 👋</Text>
        <Text style={styles.subtitle}>Prêt pour ta séance du jour ?</Text>

        <View style={styles.grid}>
          <Card style={styles.card}>
            <Text style={styles.cardTitle}>Niveaux</Text>
            <Button title="Ouvrir" onPress={() => navigation.navigate('Levels')} />
          </Card>
          <Card style={styles.card}>
            <Text style={styles.cardTitle}>Progression</Text>
            <Button title="Voir mes stats" onPress={() => navigation.navigate('Progress')} variant="secondary" />
          </Card>
        </View>

        <Button title="Se deconnecter" variant="secondary" onPress={logout} />
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: '#f8fafc' },
  container: { flex: 1, padding: 16, gap: 14 },
  title: { fontSize: 24, fontWeight: '800', color: '#0f172a' },
  subtitle: { color: '#475569', marginBottom: 4 },
  grid: { gap: 10 },
  card: { gap: 10 },
  cardTitle: { fontSize: 18, fontWeight: '700', color: '#0f172a' },
});
