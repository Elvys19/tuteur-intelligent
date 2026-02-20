import React from 'react';
import { ActivityIndicator, View } from 'react-native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import { useAuth } from '../auth/AuthContext';
import LandingScreen from '../screens/LandingScreen';
import LoginScreen from '../screens/LoginScreen';
import RegisterScreen from '../screens/RegisterScreen';
import DashboardScreen from '../screens/DashboardScreen';
import LevelsScreen from '../screens/LevelsScreen';
import SubjectsScreen from '../screens/SubjectsScreen';
import LessonsScreen from '../screens/LessonsScreen';
import LessonDetailScreen from '../screens/LessonDetailScreen';
import ExercisesScreen from '../screens/ExercisesScreen';
import ProgressScreen from '../screens/ProgressScreen';

const Stack = createNativeStackNavigator();

export default function AppNavigator() {
  const { loading, isAuthenticated } = useAuth();

  if (loading) {
    return (
      <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center' }}>
        <ActivityIndicator size="large" color="#10b981" />
      </View>
    );
  }

  return (
    <Stack.Navigator screenOptions={{ headerTitleStyle: { fontWeight: '700' } }}>
      {isAuthenticated ? (
        <>
          <Stack.Screen name="Dashboard" component={DashboardScreen} options={{ title: 'Tableau de bord' }} />
          <Stack.Screen name="Levels" component={LevelsScreen} options={{ title: 'Niveaux' }} />
          <Stack.Screen name="Subjects" component={SubjectsScreen} options={{ title: 'Matieres' }} />
          <Stack.Screen name="Lessons" component={LessonsScreen} options={{ title: 'Lecons' }} />
          <Stack.Screen name="LessonDetail" component={LessonDetailScreen} options={{ title: 'Lecon' }} />
          <Stack.Screen name="Exercises" component={ExercisesScreen} options={{ title: 'Exercices' }} />
          <Stack.Screen name="Progress" component={ProgressScreen} options={{ title: 'Progression' }} />
        </>
      ) : (
        <>
          <Stack.Screen name="Landing" component={LandingScreen} options={{ title: 'Bienvenue' }} />
          <Stack.Screen name="Login" component={LoginScreen} options={{ title: 'Connexion' }} />
          <Stack.Screen name="Register" component={RegisterScreen} options={{ title: 'Inscription' }} />
        </>
      )}
    </Stack.Navigator>
  );
}
