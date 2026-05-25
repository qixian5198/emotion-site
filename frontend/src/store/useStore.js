import { create } from 'zustand';

const useStore = create((set) => ({
  user: {
    id: 1,
    name: '访客用户',
    email: 'guest@example.com',
  },
  emotions: [
    { id: 1, mood: 'happy', note: '今天天气很好', date: '2025-05-24' },
    { id: 2, mood: 'calm', note: '完成了重要项目', date: '2025-05-23' },
    { id: 3, mood: 'anxious', note: '明天有考试', date: '2025-05-22' },
  ],
  currentMood: null,
  setCurrentMood: (mood) => set({ currentMood: mood }),
  addEmotion: (emotion) =>
    set((state) => ({
      emotions: [
        ...state.emotions,
        { ...emotion, id: Date.now(), date: new Date().toISOString().split('T')[0] },
      ],
    })),
  updateUser: (user) => set({ user }),
}));

export { useStore };
