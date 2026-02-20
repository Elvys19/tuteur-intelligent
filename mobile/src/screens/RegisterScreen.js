import React, { useState } from 'react';
import { SafeAreaView, View, Text, StyleSheet, Alert } from 'react-native';
import Input from '../components/Input';
import Button from '../components/Button';
import { useAuth } from '../auth/AuthContext';

export default function RegisterScreen() {
  const { register } = useAuth();
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);

  const handleRegister = async () => {
    if (!username || !email || !password) {
      Alert.alert('Erreur', 'Veuillez remplir tous les champs.');
      return;
    }
    try {
      setLoading(true);
      await register({ username, email, password });
    } catch (error) {
      Alert.alert('Erreur', error?.response?.data?.detail || "Inscription impossible.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.safe}>
      <View style={styles.container}>
        <Text style={styles.title}>Inscription</Text>
        <Input label="Nom utilisateur" value={username} onChangeText={setUsername} placeholder="Ex: eleve2" />
        <Input label="Email" value={email} onChangeText={setEmail} placeholder="email@exemple.com" />
        <Input label="Mot de passe" value={password} onChangeText={setPassword} placeholder="••••••••" secureTextEntry />
        <Button title={loading ? 'Creation...' : 'Creer mon compte'} onPress={handleRegister} disabled={loading} />
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: '#f8fafc' },
  container: { flex: 1, padding: 20, gap: 12, justifyContent: 'center' },
  title: { fontSize: 24, fontWeight: '800', marginBottom: 8, color: '#0f172a' },
});
