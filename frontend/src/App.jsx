import { Routes, Route, Link } from 'react-router-dom';
import Header from './components/Header';
import Home from './pages/Home';
import Diary from './pages/Diary';
import Profile from './pages/Profile';
import About from './pages/About';
import { useStore } from './store/useStore';

function App() {
  const { user } = useStore();

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-purple-50">
      <Header />
      <main className="container mx-auto px-4 py-8">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/diary" element={<Diary />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/about" element={<About />} />
        </Routes>
      </main>
      <footer className="text-center py-6 text-gray-500 text-sm">
        <p>© 2026 Emotion Site - 情感交流平台</p>
        {user && <p className="mt-1">欢迎回来, {user.name}</p>}
      </footer>
    </div>
  );
}

export default App;
