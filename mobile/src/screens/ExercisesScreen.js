import React, { useEffect, useState } from 'react';
import { SafeAreaView, FlatList, View, Text, StyleSheet, ActivityIndicator, Alert } from 'react-native';
import api from '../api/client';
import Card from '../components/Card';
import Input from '../components/Input';
import Button from '../components/Button';

export default function ExercisesScreen({ route }) {
  const lessonId = route?.params?.lessonId;
  const [exercises, setExercises] = useState([]);
  const [answers, setAnswers] = useState({});
  const [loading, setLoading] = useState(true);
  const [sendingId, setSendingId] = useState(null);

  useEffect(() => {
    let active = true;
    api
      .get(`/exercises/?lesson_id=${lessonId}`)
      .then((res) => {
        if (active) setExercises(Array.isArray(res.data) ? res.data : []);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [lessonId]);

  const submit = async (exercise) => {
    try {
      setSendingId(exercise.id);
      const payload = { exercise: exercise.id, answer: answers[exercise.id] || '' };
      const res = await api.post('/submissions/', payload);
      Alert.alert(
        'Resultat',
        `Score: ${res.data?.score ?? '-'}\nRetour: ${res.data?.feedback || 'Soumission envoyee.'}`
      );
    } catch (error) {
      Alert.alert('Erreur', error?.response?.data?.detail || 'Impossible d envoyer la reponse.');
    } finally {
      setSendingId(null);
    }
  };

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
      <FlatList
        data={exercises}
        keyExtractor={(item) => String(item.id)}
        contentContainerStyle={styles.list}
        renderItem={({ item }) => (
          <Card style={styles.card}>
            <Text style={styles.question}>{item.question}</Text>
            <Input
              label="Votre reponse"
              value={answers[item.id] || ''}
              onChangeText={(value) => setAnswers((prev) => ({ ...prev, [item.id]: value }))}
              placeholder="Tapez votre reponse"
            />
            <Button
              title={sendingId === item.id ? 'Envoi...' : 'Valider la reponse'}
              onPress={() => submit(item)}
              disabled={sendingId === item.id}
            />
          </Card>
        )}
        ListEmptyComponent={<Text style={styles.empty}>Aucun exercice disponible.</Text>}
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: '#f8fafc' },
  center: { flex: 1, alignItems: 'center', justifyContent: 'center' },
  list: { padding: 16, gap: 10 },
  card: { gap: 10 },
  question: { fontSize: 16, fontWeight: '700', color: '#0f172a' },
  empty: { textAlign: 'center', color: '#64748b', marginTop: 24 },
});
