import { useStore } from '../store/useStore';

function Profile() {
  const { user, emotions } = useStore();

  const totalRecords = emotions.length;
  const moodCounts = emotions.reduce((acc, emotion) => {
    acc[emotion.mood] = (acc[emotion.mood] || 0) + 1;
    return acc;
  }, {});

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <section className="bg-white rounded-xl shadow-lg p-8">
        <h1 className="text-3xl font-bold text-gray-800 mb-6">个人资料</h1>

        <div className="flex items-center gap-6 mb-8">
          <div className="w-24 h-24 bg-gradient-to-br from-purple-400 to-pink-400 rounded-full flex items-center justify-center text-white text-3xl font-bold">
            {user?.name?.charAt(0) || '用'}
          </div>
          <div>
            <h2 className="text-2xl font-semibold text-gray-800">{user?.name || '访客用户'}</h2>
            <p className="text-gray-600">{user?.email || 'guest@example.com'}</p>
            <p className="text-sm text-gray-500 mt-1">用户ID: {user?.id || 'N/A'}</p>
          </div>
        </div>

        <div className="border-t pt-6">
          <h3 className="text-lg font-medium text-gray-800 mb-4">统计数据</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="bg-purple-50 p-4 rounded-lg text-center">
              <p className="text-3xl font-bold text-purple-600">{totalRecords}</p>
              <p className="text-sm text-gray-600 mt-1">心情记录</p>
            </div>
            <div className="bg-pink-50 p-4 rounded-lg text-center">
              <p className="text-3xl font-bold text-pink-600">{Object.keys(moodCounts).length}</p>
              <p className="text-sm text-gray-600 mt-1">不同心情</p>
            </div>
            <div className="bg-blue-50 p-4 rounded-lg text-center">
              <p className="text-3xl font-bold text-blue-600">
                {totalRecords > 0 ? Math.round((Object.values(moodCounts).reduce((a, b) => a + b, 0) / totalRecords) * 100) / 100 : 0}
              </p>
              <p className="text-sm text-gray-600 mt-1">平均心情</p>
            </div>
            <div className="bg-green-50 p-4 rounded-lg text-center">
              <p className="text-3xl font-bold text-green-600">
                {new Date().toLocaleDateString('zh-CN')}
              </p>
              <p className="text-sm text-gray-600 mt-1">今天</p>
            </div>
          </div>
        </div>
      </section>

      <section className="bg-white rounded-xl shadow-lg p-8">
        <h3 className="text-lg font-medium text-gray-800 mb-4">心情分布</h3>
        {totalRecords === 0 ? (
          <p className="text-gray-500 text-center py-8">还没有记录，开始记录你的第一个心情吧！</p>
        ) : (
          <div className="space-y-3">
            {Object.entries(moodCounts).map(([mood, count]) => (
              <div key={mood} className="flex items-center gap-4">
                <span className="text-2xl">
                  {mood === 'happy' ? '😊' :
                   mood === 'calm' ? '😌' :
                   mood === 'anxious' ? '😰' :
                   mood === 'sad' ? '😢' :
                   mood === 'excited' ? '🎉' :
                   mood === 'angry' ? '😠' : '😶'}
                </span>
                <div className="flex-1 bg-gray-200 rounded-full h-4 overflow-hidden">
                  <div
                    className="bg-purple-500 h-full rounded-full"
                    style={{ width: `${(count / totalRecords) * 100}%` }}
                  />
                </div>
                <span className="text-sm font-medium text-gray-700 w-12 text-right">
                  {count} ({((count / totalRecords) * 100).toFixed(1)}%)
                </span>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

export default Profile;
