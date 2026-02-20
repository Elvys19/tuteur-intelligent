import React, { useEffect, useState } from 'react';
import { SafeAreaView, ScrollView, Text, StyleSheet, ActivityIndicator, View } from 'react-native';
import api from '../api/client';
import Card from '../components/Card';
import Button from '../components/Button';

function stripHtml(html) {
  return String(html || '').replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim();
}

export default function LessonDetailScreen({ route, navigation }) {
  const lessonId = route?.params?.lessonId;
  const [lesson, setLesson] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    api
      .get(`/lessons/${lessonId}/`)
      .then((res) => {
        if (active) setLesson(res.data || null);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [lessonId]);

  if (loading) {
    return (
      <SafeAreaView style={styles.safe}>
        <View style={styles.center}>
          <ActivityIndicator size="large" color="#10b981" />
        </View>
      </SafeAreaView>
    );
  }

  if (!lesson) {
    return (
      <SafeAreaView style={styles.safe}>
        <View style={styles.center}>
          <Text>Lecon introuvable.</Text>
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.safe}>
      <ScrollView contentContainerStyle={styles.content}>
        <Card style={{ gap: 10 }}>
          <Text style={styles.title}>{lesson.title}</Text>
          <Text style={styles.body}>{stripHtml(lesson.content)}</Text>
        </Card>

        <Button title="Mode vocal (bientot)" variant="secondary" onPress={() => {}} />
        <Button title="S'entrainer" onPress={() => navigation.navigate('Exercises', { lessonId: lesson.id })} />
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: '#f8fafc' },
  center: { flex: 1, alignItems: 'center', justifyContent: 'center' },
  content: { padding: 16, gap: 12 },
  title: { fontSize: 22, fontWeight: '800', color: '#0f172a' },
  body: { fontSize: 15, color: '#334155', lineHeight: 22 },
});
