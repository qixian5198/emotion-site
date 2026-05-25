import { Link } from 'react-router-dom';

function About() {
  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <section className="bg-white rounded-xl shadow-lg p-8 text-center">
        <h1 className="text-4xl font-bold text-gray-800 mb-4">
          关于 <span className="text-purple-600">Emotion Site</span>
        </h1>
        <p className="text-xl text-gray-600 max-w-2xl mx-auto">
          一个简洁而温暖的情感记录与分享平台
        </p>
      </section>

      <section className="bg-white rounded-xl shadow-lg p-8">
        <h2 className="text-2xl font-bold text-gray-800 mb-4">我们的使命</h2>
        <p className="text-gray-700 leading-relaxed mb-6">
          Emotion Site 致力于帮助用户更好地理解和管理自己的情绪。我们相信，
          记录情感是自我认知和心理健康的基石。通过简单直观的界面，
          我们鼓励用户每天花几分钟时间，记录当下的心情，反思生活中的点滴。
        </p>
        <p className="text-gray-700 leading-relaxed">
          无论你是开心、平静、焦虑还是悲伤，这里都是你自由表达的空间。
          你的情感数据只属于你，我们绝不收集或分享你的个人记录。
        </p>
      </section>

      <section className="bg-white rounded-xl shadow-lg p-8">
        <h2 className="text-2xl font-bold text-gray-800 mb-4">主要功能</h2>
        <div className="grid md:grid-cols-2 gap-6">
          <div className="border rounded-lg p-6">
            <div className="text-3xl mb-3">📝</div>
            <h3 className="text-lg font-semibold text-gray-800 mb-2">心情日记</h3>
            <p className="text-gray-600">
              轻松记录每天的心情，选择情绪状态，写下你的想法和感受。
              支持六种基础情绪：开心、平静、焦虑、悲伤、兴奋、愤怒。
            </p>
          </div>
          <div className="border rounded-lg p-6">
            <div className="text-3xl mb-3">📊</div>
            <h3 className="text-lg font-semibold text-gray-800 mb-2">数据统计</h3>
            <p className="text-gray-600">
              自动统计你的情绪变化趋势，帮助你了解自己的情感模式。
              通过可视化图表查看心情分布和变化规律。
            </p>
          </div>
          <div className="border rounded-lg p-6">
            <div className="text-3xl mb-3">🔒</div>
            <h3 className="text-lg font-semibold text-gray-800 mb-2">隐私保护</h3>
            <p className="text-gray-600">
              你的所有数据都存储在本地浏览器的状态中，不会上传到任何服务器。
              你可以完全控制自己的信息，随时清除记录。
            </p>
          </div>
          <div className="border rounded-lg p-6">
            <div className="text-3xl mb-3">🎨</div>
            <h3 className="text-lg font-semibold text-gray-800 mb-2">优雅设计</h3>
            <p className="text-gray-600">
              采用现代化的UI设计，柔和的色彩搭配，流畅的交互体验。
              响应式布局，在各种设备上都能完美呈现。
            </p>
          </div>
        </div>
      </section>

      <section className="bg-white rounded-xl shadow-lg p-8">
        <h2 className="text-2xl font-bold text-gray-800 mb-4">技术栈</h2>
        <div className="flex flex-wrap gap-3">
          {['React 18', 'React Router v6', 'Zustand', 'Vite', 'Tailwind CSS', 'JavaScript ES6+'].map((tech) => (
            <span
              key={tech}
              className="bg-purple-100 text-purple-700 px-4 py-2 rounded-full text-sm font-medium"
            >
              {tech}
            </span>
          ))}
        </div>
      </section>

      <section className="bg-white rounded-xl shadow-lg p-8 text-center">
        <h2 className="text-2xl font-bold text-gray-800 mb-4">开始使用</h2>
        <p className="text-gray-600 mb-6">
          准备好记录你的情感旅程了吗？前往心情日记页面，写下你的第一条记录。
        </p>
        <Link
          to="/diary"
          className="bg-purple-600 text-white px-8 py-3 rounded-lg font-medium hover:bg-purple-700 transition-colors inline-block"
        >
          去写日记
        </Link>
      </section>

      <footer className="text-center py-6 text-gray-500 text-sm">
        <p>© 2026 Emotion Site - 情感交流平台</p>
        <p className="mt-1">用代码构建温暖</p>
      </footer>
    </div>
  );
}

export default About;
