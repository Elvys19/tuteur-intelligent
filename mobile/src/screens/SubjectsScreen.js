import React, { useEffect, useState } from 'react';
import { SafeAreaView, FlatList, View, Text, StyleSheet, Pressable, ActivityIndicator } from 'react-native';
import api from '../api/client';
import Card from '../components/Card';

export default function SubjectsScreen({ route, navigation }) {
  const levelId = route?.params?.levelId;
  const [subjects, setSubjects] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    api
      .get(`/subjects/?level_id=${levelId}`)
      .then((res) => {
        if (active) setSubjects(Array.isArray(res.data) ? res.data : []);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [levelId]);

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
        data={subjects}
        keyExtractor={(item) => String(item.id)}
        contentContainerStyle={styles.list}
        renderItem={({ item }) => (
          <Pressable onPress={() => navigation.navigate('Lessons', { subjectId: item.id, subjectName: item.name })}>
            <Card style={styles.card}>
              <Text style={styles.name}>{item.name}</Text>
              {!!item.description && <Text style={styles.desc}>{item.description}</Text>}
            </Card>
          </Pressable>
        )}
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: '#f8fafc' },
  center: { flex: 1, alignItems: 'center', justifyContent: 'center' },
  list: { padding: 16, gap: 10 },
  card: { gap: 6 },
  name: { fontSize: 17, fontWeight: '700', color: '#0f172a' },
  desc: { color: '#64748b' },
});
