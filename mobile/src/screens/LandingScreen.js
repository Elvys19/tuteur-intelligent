import React from 'react';
import { SafeAreaView, View, Text, StyleSheet } from 'react-native';
import Button from '../components/Button';

export default function LandingScreen({ navigation }) {
  return (
    <SafeAreaView style={styles.safe}>
      <View style={styles.container}>
        <Text style={styles.title}>Tuteur Intelligent</Text>
        <Text style={styles.subtitle}>Apprends chaque jour avec des exercices simples et utiles.</Text>
        <View style={styles.actions}>
          <Button title="Se connecter" onPress={() => navigation.navigate('Login')} />
          <Button title="Creer un compte" variant="secondary" onPress={() => navigation.navigate('Register')} />
        </View>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: '#f8fafc' },
  container: { flex: 1, padding: 20, justifyContent: 'center', gap: 16 },
  title: { fontSize: 30, fontWeight: '800', color: '#0f172a' },
  subtitle: { fontSize: 16, color: '#475569', lineHeight: 22 },
  actions: { gap: 10, marginTop: 8 },
});
