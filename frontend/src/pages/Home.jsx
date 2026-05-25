import { Link } from 'react-router-dom';
import { useStore } from '../store/useStore';

function Home() {
  const { emotions, user } = useStore();
  const recentEmotions = emotions.slice(0, 3);

  const moodEmojis = {
    happy: '😊',
    calm: '😌',
    anxious: '😰',
    sad: '😢',
    excited: '🎉',
    angry: '😠',
  };

  return (
    <div className="space-y-8">
      <section className="text-center py-12 bg-white rounded-2xl shadow-lg">
        <h1 className="text-4xl font-bold text-gray-800 mb-4">
          欢迎来到<span className="text-purple-600">情感交流</span>社区
        </h1>
        <p className="text-xl text-gray-600 mb-8 max-w-2xl mx-auto">
          记录你的情绪，分享你的故事，与关心你的人建立真实的连接
        </p>
        <div className="space-x-4">
          <Link
            to="/diary"
            className="bg-purple-600 text-white px-8 py-3 rounded-lg font-medium hover:bg-purple-700 transition-colors"
          >
            记录心情
          </Link>
          <Link
            to="/about"
            className="border-2 border-purple-600 text-purple-600 px-8 py-3 rounded-lg font-medium hover:bg-purple-50 transition-colors"
          >
            了解更多
          </Link>
        </div>
      </section>

      <section>
        <h2 className="text-2xl font-semibold text-gray-800 mb-4">最新分享</h2>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {recentEmotions.map((emotion) => (
            <div
              key={emotion.id}
              className="bg-white p-6 rounded-xl shadow-md hover:shadow-lg transition-shadow"
            >
              <div className="flex items-start justify-between mb-3">
                <span className="text-3xl">
                  {moodEmojis[emotion.mood] || '😶'}
                </span>
                <span className="text-sm text-gray-500">{emotion.date}</span>
              </div>
              <p className="text-gray-700">{emotion.note}</p>
            </div>
          ))}
        </div>
      </section>

      {user && (
        <section className="bg-gradient-to-r from-purple-100 to-pink-100 p-8 rounded-2xl">
          <h2 className="text-2xl font-semibold text-gray-800 mb-4">
            你好, {user.name}!
          </h2>
          <p className="text-gray-700 mb-6">
            你已经记录了 {emotions.length} 条心情记录。继续保持，情绪管理是一段旅程。
          </p>
          <Link
            to="/diary"
            className="inline-block bg-purple-600 text-white px-6 py-2 rounded-lg font-medium hover:bg-purple-700 transition-colors"
          >
            写日记
          </Link>
        </section>
      )}
    </div>
  );
}

export default Home;
