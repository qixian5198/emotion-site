import { useState } from 'react';
import { useStore } from '../store/useStore';

const MOODS = [
  { value: 'happy', label: '开心', emoji: '😊', color: 'bg-yellow-100 border-yellow-300' },
  { value: 'calm', label: '平静', emoji: '😌', color: 'bg-blue-100 border-blue-300' },
  { value: 'anxious', label: '焦虑', emoji: '😰', color: 'bg-orange-100 border-orange-300' },
  { value: 'sad', label: '悲伤', emoji: '😢', color: 'bg-gray-100 border-gray-300' },
  { value: 'excited', label: '兴奋', emoji: '🎉', color: 'bg-pink-100 border-pink-300' },
  { value: 'angry', label: '愤怒', emoji: '😠', color: 'bg-red-100 border-red-300' },
];

function Diary() {
  const { emotions, addEmotion } = useStore();
  const [selectedMood, setSelectedMood] = useState('');
  const [note, setNote] = useState('');
  const [errors, setErrors] = useState({});

  const handleSubmit = (e) => {
    e.preventDefault();
    const newErrors = {};
    if (!selectedMood) newErrors.mood = '请选择心情';
    if (!note.trim()) newErrors.note = '请输入心情记录';
    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }
    addEmotion({ mood: selectedMood, note: note.trim() });
    setSelectedMood('');
    setNote('');
    setErrors({});
  };

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <section>
        <h1 className="text-3xl font-bold text-gray-800 mb-6">心情日记</h1>
        <div className="bg-white rounded-xl shadow-lg p-6">
          <h2 className="text-xl font-semibold mb-4">记录此刻的心情</h2>
          <form onSubmit={handleSubmit} className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                选择你的心情
              </label>
              <div className="grid grid-cols-3 md:grid-cols-6 gap-3">
                {MOODS.map((mood) => (
                  <button
                    key={mood.value}
                    type="button"
                    onClick={() => {
                      setSelectedMood(mood.value);
                      setErrors((prev) => ({ ...prev, mood: null }));
                    }}
                    className={`p-3 rounded-lg border-2 transition-all ${
                      selectedMood === mood.value
                        ? `${mood.color} ring-2 ring-offset-2 ring-purple-400`
                        : 'bg-white border-gray-200 hover:border-purple-300'
                    }`}
                  >
                    <span className="text-2xl block mb-1">{mood.emoji}</span>
                    <span className="text-sm">{mood.label}</span>
                  </button>
                ))}
              </div>
              {errors.mood && (
                <p className="mt-2 text-sm text-red-600">{errors.mood}</p>
              )}
            </div>

            <div>
              <label
                htmlFor="note"
                className="block text-sm font-medium text-gray-700 mb-2"
              >
                记录你的想法
              </label>
              <textarea
                id="note"
                rows={4}
                value={note}
                onChange={(e) => {
                  setNote(e.target.value);
                  setErrors((prev) => ({ ...prev, note: null }));
                }}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent resize-none"
                placeholder="今天发生了什么事？你现在感觉如何？"
              />
              {errors.note && (
                <p className="mt-2 text-sm text-red-600">{errors.note}</p>
              )}
            </div>

            <button
              type="submit"
              className="w-full bg-purple-600 text-white py-3 rounded-lg font-medium hover:bg-purple-700 transition-colors"
            >
              保存记录
            </button>
          </form>
        </div>
      </section>

      <section>
        <h2 className="text-2xl font-semibold text-gray-800 mb-4">历史记录</h2>
        <div className="space-y-4">
          {emotions.length === 0 ? (
            <p className="text-gray-500 text-center py-8">
              还没有记录，开始记录你的第一个心情吧！
            </p>
          ) : (
            emotions
              .slice()
              .sort((a, b) => new Date(b.date) - new Date(a.date))
              .map((emotion) => {
                const mood = MOODS.find((m) => m.value === emotion.mood);
                return (
                  <div
                    key={emotion.id}
                    className="bg-white p-5 rounded-xl shadow-md"
                  >
                    <div className="flex items-start justify-between">
                      <div className="flex items-center gap-3">
                        <span className="text-2xl">{mood?.emoji}</span>
                        <div>
                          <span className="font-medium text-gray-800">
                            {mood?.label}
                          </span>
                          <span className="ml-2 text-sm text-gray-500">
                            {emotion.date}
                          </span>
                        </div>
                      </div>
                    </div>
                    <p className="mt-3 text-gray-700 whitespace pre-wrap">
                      {emotion.note}
                    </p>
                  </div>
                );
              })
          )}
        </div>
      </section>
    </div>
  );
}

export default Diary;
