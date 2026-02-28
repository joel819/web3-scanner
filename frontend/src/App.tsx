import { useState, useEffect } from 'react';
import {
  Rocket,
  Search,
  LayoutDashboard,
  FolderKanban,
  BarChart3,
  Compass,
  Settings,
  Shield,
  Code2,
  Trophy,
  Coins,
  ArrowUpRight,
  TrendingUp,
  Users,
  Activity,
  Globe,
  PieChart,
  Zap,
  RefreshCw
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

// --- Utils ---
function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

// --- Icons ---
const XIcon = ({ className }: { className?: string }) => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" className={className}>
    <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z" />
  </svg>
);

// --- Types ---
interface Project {
  name: string;
  description: string;
  url: string;
  score: number;
  source: string;
  category: string;
  timestamp: string;
  extra?: {
    stars?: number;
    language?: string;
    [key: string]: any;
  };
}

interface Stats {
  total: number;
  promising: number;
  github: number;
  funding: number;
  hackathons: number;
}

type View = 'dashboard' | 'projects' | 'analytics' | 'discovery' | 'settings';

// --- Components ---

const SidebarItem = ({ icon: Icon, label, active = false, onClick }: { icon: any, label: string, active?: boolean, onClick: () => void }) => (
  <button
    onClick={onClick}
    className={cn(
      "w-full flex items-center gap-3 px-4 py-3 rounded-xl cursor-pointer transition-all duration-300 group relative",
      active ? "bg-brand-purple/15 text-white" : "text-zinc-500 hover:text-zinc-200 hover:bg-white/5"
    )}
  >
    <Icon className={cn("w-5 h-5 transition-transform duration-300", active ? "text-brand-purple scale-110" : "group-hover:scale-110")} />
    <span className="font-semibold text-sm">{label}</span>
    {active && (
      <motion.div
        layoutId="sidebar-indicator"
        className="absolute left-0 w-1 h-6 bg-brand-purple rounded-r-full shadow-[0_0_12px_rgba(168,85,247,0.8)]"
      />
    )}
  </button>
);

const StatCard = ({ icon: Icon, label, value, color }: { icon: any, label: string, value: string | number, color: string }) => (
  <div className="glass-dark p-6 rounded-2xl flex flex-col gap-4 border border-white/5 hover:border-white/10 transition-all duration-300 group">
    <div className="flex items-center justify-between">
      <span className="text-zinc-500 text-xs font-bold uppercase tracking-widest">{label}</span>
      <div className={cn("p-2.5 rounded-xl bg-opacity-10 group-hover:scale-110 transition-transform duration-300", color.replace('text-', 'bg-'))}>
        <Icon className={cn("w-4 h-4", color)} />
      </div>
    </div>
    <div className="text-3xl font-extrabold tracking-tight group-hover:translate-x-1 transition-transform">{value}</div>
  </div>
);

const ProjectCard = ({ project }: { project: Project }) => {
  const getScoreColor = (score: number) => {
    if (score >= 70) return "text-emerald-400 bg-emerald-400/10 border-emerald-400/20";
    if (score >= 40) return "text-amber-400 bg-amber-400/10 border-amber-400/20";
    return "text-zinc-400 bg-zinc-400/10 border-zinc-400/20";
  };

  const isXSignal = project.source?.toLowerCase().includes('news') || project.source?.toLowerCase().includes('twitter');

  return (
    <motion.div
      layout
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, scale: 0.95 }}
      whileHover={{ y: -6, boxShadow: "0 20px 25px -5px rgb(0 0 0 / 0.1), 0 8px 10px -6px rgb(0 0 0 / 0.1)" }}
      className="glass-dark p-6 rounded-3xl group flex flex-col gap-5 border border-white/5 hover:border-brand-purple/20 transition-all duration-500"
    >
      <div className="flex items-start justify-between gap-4">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-brand-purple/20 to-brand-cyan/20 flex items-center justify-center border border-white/10 group-hover:border-brand-purple/40 transition-all duration-500">
            {isXSignal ? <XIcon /> : (
              project.category?.toLowerCase() === 'github' ? <Code2 className="w-6 h-6 text-zinc-300" /> :
                project.category?.toLowerCase() === 'funding' ? <Coins className="w-6 h-6 text-zinc-300" /> :
                  project.category?.toLowerCase() === 'hackathon' ? <Trophy className="w-6 h-6 text-zinc-300" /> :
                    <Shield className="w-6 h-6 text-zinc-300" />
            )}
          </div>
          <div>
            <h3 className="font-bold text-lg leading-tight group-hover:text-brand-cyan transition-colors line-clamp-1">{project.name}</h3>
            <div className="flex items-center gap-2 mt-1">
              <span className="text-[10px] text-zinc-500 font-bold uppercase tracking-wider">{project.source}</span>
            </div>
          </div>
        </div>
        <div className={cn("px-3 py-1.5 rounded-xl text-[10px] font-black tracking-tighter border shadow-sm", getScoreColor(project.score || 0))}>
          {(project.score || 0).toFixed(0)} PTS
        </div>
      </div>

      <p className="text-sm text-zinc-400 leading-relaxed line-clamp-3 font-medium">
        {project.description}
      </p>

      <div className="mt-auto pt-4 flex items-center justify-between border-t border-white/5">
        <div className="flex items-center gap-2">
          <span className="px-2.5 py-1 rounded-lg bg-zinc-800/50 border border-white/5 text-[9px] font-black uppercase tracking-widest text-zinc-500 group-hover:text-zinc-300 transition-colors">
            {project.category}
          </span>
          {project.extra?.language && (
            <span className="px-2.5 py-1 rounded-lg bg-zinc-800/50 border border-white/5 text-[9px] font-black uppercase tracking-widest text-zinc-500 group-hover:text-zinc-300 transition-colors">
              {project.extra.language}
            </span>
          )}
        </div>
        <a
          href={project.url}
          target="_blank"
          rel="noopener noreferrer"
          className="flex items-center gap-2 px-3 py-2 rounded-xl bg-brand-purple/10 hover:bg-brand-purple/20 text-brand-purple transition-all duration-300 group/link"
        >
          <span className="text-[10px] font-bold uppercase tracking-wider">Source</span>
          <ArrowUpRight className="w-3 h-3 group-hover/link:translate-x-0.5 group-hover/link:-translate-y-0.5 transition-transform" />
        </a>
      </div>
    </motion.div>
  );
};

// --- View Content ---

const DashboardView = ({ stats, projects, loading, activeTab, setActiveTab }: any) => {
  const filteredProjects = projects.filter((p: any) => {
    if (activeTab === 'all') return true;
    if (activeTab === 'promising') return p.score >= 55;
    if (activeTab === 'early_adopters') {
      // Same logic as backend: score >= 55 OR stars >= 10 OR forks >= 5 OR buzz >= 60
      const stars = p.extra?.stars || 0;
      const forks = p.extra?.forks || 0;
      const buzz = p.score_breakdown?.buzz || 0;
      return p.score >= 55 || stars >= 10 || forks >= 5 || buzz >= 60;
    }
    if (activeTab === 'social_signal') return p.source?.toLowerCase().includes('news') || p.source?.toLowerCase().includes('twitter');
    return p.category?.toLowerCase() === activeTab;
  }).slice(0, 12); // Show top 12 on dashboard

  const tabs = [
    { id: 'all', label: 'All Projects', icon: Compass },
    { id: 'promising', label: 'Top Scored', icon: Trophy },
    { id: 'early_adopters', label: 'Early Adopters', icon: Users },
    { id: 'social_signal', label: 'X (Twitter)', icon: XIcon },
    { id: 'github', label: 'GitHub', icon: Code2 },
    { id: 'funding', label: 'Funding', icon: Coins },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="space-y-12"
    >
      <header>
        <h2 className="text-4xl font-black tracking-tight mb-3">
          Overview <span className="text-brand-purple text-5xl">.</span>
        </h2>
        <p className="text-zinc-500 text-sm font-semibold max-w-2xl leading-relaxed">
          Real-time metrics and discovery signals from across the Web3 ecosystem.
          Monitoring {stats?.total || 0} active signals today.
        </p>
      </header>

      <section className="grid grid-cols-4 gap-6">
        <StatCard icon={TrendingUp} label="Signal Velocity" value={stats?.total || 0} color="text-brand-purple" />
        <StatCard icon={Activity} label="Code Activity" value={stats?.github || 0} color="text-brand-cyan" />
        <StatCard icon={Coins} label="New Funding" value={stats?.funding || 0} color="text-emerald-400" />
        <StatCard icon={Users} label="Early Adopters" value={stats?.promising || 0} color="text-amber-400" />
      </section>

      <section className="space-y-8">
        <div className="flex items-center justify-between">
          <h3 className="text-xl font-bold flex items-center gap-2">
            Recent Discovery Highlights
            <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse shadow-[0_0_8px_rgba(16,185,129,0.5)]" />
          </h3>
          <div className="flex items-center gap-2 p-1 bg-white/5 border border-white/10 rounded-2xl">
            {tabs.map(tab => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={cn(
                  "flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold transition-all duration-300",
                  activeTab === tab.id ? "bg-white text-black shadow-lg" : "text-zinc-500 hover:text-white"
                )}
              >
                <tab.icon className="w-3.5 h-3.5" />
                {tab.label}
              </button>
            ))}
          </div>
        </div>

        {loading ? (
          <div className="grid grid-cols-3 gap-8">
            {[1, 2, 3, 4, 5, 6].map(i => (
              <div key={i} className="glass-dark h-[240px] rounded-3xl animate-pulse" />
            ))}
          </div>
        ) : (
          <div className="grid grid-cols-3 gap-8">
            <AnimatePresence mode='popLayout'>
              {filteredProjects.map((project: any) => (
                <ProjectCard key={project.url} project={project} />
              ))}
            </AnimatePresence>
          </div>
        )}
      </section>
    </motion.div>
  );
};

const ProjectsView = ({ projects, loading }: any) => {
  const [activeTab, setActiveTab] = useState('all');

  const filteredProjects = projects.filter((p: any) => {
    if (activeTab === 'all') return true;
    if (activeTab === 'promising') return p.score >= 55;
    if (activeTab === 'early_adopters') {
      const stars = p.extra?.stars || 0;
      const forks = p.extra?.forks || 0;
      const buzz = p.score_breakdown?.buzz || 0;
      return p.score >= 55 || stars >= 10 || forks >= 5 || buzz >= 60;
    }
    if (activeTab === 'social_signal') return p.source?.toLowerCase().includes('news') || p.source?.toLowerCase().includes('twitter');
    return p.category?.toLowerCase() === activeTab;
  });

  const tabs = [
    { id: 'all', label: 'All Projects', icon: Compass },
    { id: 'promising', label: 'Top Scored', icon: Trophy },
    { id: 'early_adopters', label: 'Early Adopters', icon: Users },
    { id: 'social_signal', label: 'X (Twitter)', icon: XIcon },
    { id: 'github', label: 'GitHub', icon: Code2 },
    { id: 'funding', label: 'Funding', icon: Coins },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      className="space-y-12"
    >
      <header className="flex items-end justify-between">
        <div>
          <h2 className="text-4xl font-black tracking-tight mb-3">Project Database</h2>
          <p className="text-zinc-500 text-sm font-semibold max-w-2xl leading-relaxed">
            Deep dive into the complete archive of {projects.length} discovered projects.
          </p>
        </div>
        <div className="flex items-center gap-2 p-1 bg-white/5 border border-white/10 rounded-2xl">
          {tabs.map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={cn(
                "flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold transition-all duration-300",
                activeTab === tab.id ? "bg-white text-black shadow-lg" : "text-zinc-500 hover:text-white"
              )}
            >
              <tab.icon className="w-3.5 h-3.5" />
              {tab.label}
            </button>
          ))}
        </div>
      </header>

      <div className="grid grid-cols-3 gap-8">
        {loading ? (
          [1, 2, 3, 4, 5, 6, 7, 8, 9].map(i => (
            <div key={i} className="glass-dark h-[240px] rounded-3xl animate-pulse" />
          ))
        ) : (
          <AnimatePresence mode='popLayout'>
            {filteredProjects.map((project: any) => (
              <ProjectCard key={project.url} project={project} />
            ))}
          </AnimatePresence>
        )}
      </div>
    </motion.div>
  );
};

const AnalyticsView = ({ stats, projects }: any) => {
  const categoryCounts = projects.reduce((acc: any, p: Project) => {
    acc[p.category] = (acc[p.category] || 0) + 1;
    return acc;
  }, {});

  const topCategories = Object.entries(categoryCounts)
    .sort(([, a], [, b]) => (b as number) - (a as number))
    .slice(0, 5);

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.98 }}
      animate={{ opacity: 1, scale: 1 }}
      className="space-y-12"
    >
      <header>
        <h2 className="text-4xl font-black tracking-tight mb-3">Ecosystem Analysis</h2>
        <p className="text-zinc-500 text-sm font-semibold max-w-2xl leading-relaxed">
          Quantitative breakdown of discovered projects across different categories and platforms.
        </p>
      </header>

      <div className="grid grid-cols-2 gap-8">
        <div className="glass-dark p-8 rounded-3xl border border-white/5 space-y-6">
          <h3 className="text-lg font-bold flex items-center gap-2">
            <PieChart className="w-5 h-5 text-brand-purple" />
            Category Distribution
          </h3>
          <div className="space-y-4">
            {topCategories.map(([cat, count]) => (
              <div key={cat} className="space-y-1">
                <div className="flex justify-between text-xs font-bold uppercase tracking-wider text-zinc-400">
                  <span>{cat}</span>
                  <span>{count as number}</span>
                </div>
                <div className="w-full h-2 bg-white/5 rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${projects.length > 0 ? ((count as number) / projects.length) * 100 : 0}%` }}
                    className="h-full bg-brand-purple rounded-full"
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="glass-dark p-8 rounded-3xl border border-white/5 space-y-6">
          <h3 className="text-lg font-bold flex items-center gap-2">
            <TrendingUp className="w-5 h-5 text-brand-cyan" />
            Platform Breakdown
          </h3>
          <div className="grid grid-cols-2 gap-4">
            <div className="bg-white/5 p-4 rounded-2xl border border-white/5">
              <span className="text-xs text-zinc-500 block mb-1">GitHub Repos</span>
              <span className="text-2xl font-black text-brand-cyan">{stats?.github || 0}</span>
            </div>
            <div className="bg-white/5 p-4 rounded-2xl border border-white/5">
              <span className="text-xs text-zinc-500 block mb-1">Hackathons</span>
              <span className="text-2xl font-black text-white">{stats?.hackathons || 0}</span>
            </div>
            <div className="bg-white/5 p-4 rounded-2xl border border-white/5">
              <span className="text-xs text-zinc-500 block mb-1">Funding Rounds</span>
              <span className="text-2xl font-black text-emerald-400">{stats?.funding || 0}</span>
            </div>
            <div className="bg-white/5 p-4 rounded-2xl border border-white/5">
              <span className="text-xs text-zinc-500 block mb-1">Promising</span>
              <span className="text-2xl font-black text-amber-500">{stats?.promising || 0}</span>
            </div>
          </div>
        </div>
      </div>
    </motion.div>
  );
};

const DiscoveryView = ({ projects }: any) => {
  const recentSignals = projects.slice(0, 15);

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="space-y-12"
    >
      <header>
        <h2 className="text-4xl font-black tracking-tight mb-3">Signal Explorer</h2>
        <p className="text-zinc-500 text-sm font-semibold max-w-2xl leading-relaxed">
          Live feed of discovery signals. Discover trends before they hit the headlines.
        </p>
      </header>

      <div className="glass-dark rounded-3xl border border-white/5 overflow-hidden">
        <div className="p-6 border-b border-white/5 flex items-center justify-between bg-white/[0.02]">
          <div className="flex items-center gap-2">
            <Zap className="w-5 h-5 text-brand-cyan" />
            <h3 className="text-lg font-bold">Live Signal Pulse</h3>
          </div>
          <div className="flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-500 text-[10px] font-black uppercase tracking-widest">
            <div className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-ping" />
            Live
          </div>
        </div>
        <div className="divide-y divide-white/5">
          {recentSignals.map((p: Project, i: number) => (
            <motion.div
              key={i}
              initial={{ x: -10, opacity: 0 }}
              animate={{ x: 0, opacity: 1 }}
              transition={{ delay: i * 0.05 }}
              className="p-6 hover:bg-white/[0.02] transition-colors flex items-center justify-between group"
            >
              <div className="flex items-center gap-6">
                <div className="w-10 h-10 rounded-xl bg-zinc-900 flex items-center justify-center border border-white/10 group-hover:border-brand-purple/50 transition-colors">
                  {p.source?.toLowerCase().includes('twitter') ? <XIcon /> : <Globe className="w-5 h-5 text-zinc-500" />}
                </div>
                <div>
                  <h4 className="font-bold text-sm text-zinc-200">{p.name}</h4>
                  <p className="text-xs text-zinc-500 line-clamp-1 mt-1">{p.description}</p>
                </div>
              </div>
              <div className="flex items-center gap-4">
                <span className="text-[10px] font-black text-zinc-600 bg-white/5 px-2 py-1 rounded-lg uppercase tracking-wider">{p.category}</span>
                <a href={p.url} target="_blank" rel="noopener noreferrer" className="p-2 rounded-lg bg-white/5 border border-white/5 text-zinc-500 hover:text-white hover:border-white/20 transition-all">
                  <ArrowUpRight className="w-4 h-4" />
                </a>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </motion.div>
  );
};

// --- Main App ---

export default function App() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [stats, setStats] = useState<Stats | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('all');
  const [view, setView] = useState<View>('dashboard');

  const fetchData = async () => {
    setLoading(true);
    try {
      const [projRes, statsRes] = await Promise.all([
        fetch('http://localhost:8000/api/projects'),
        fetch('http://localhost:8000/api/stats')
      ]);
      const projData = await projRes.json();
      const statsData = await statsRes.json();
      setProjects(projData);
      setStats(statsData);
    } catch (err) {
      console.error('Failed to fetch data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  return (
    <div className="flex min-h-screen bg-tinted text-white selection:bg-brand-purple/30">
      {/* Sidebar */}
      <aside className="w-72 border-r border-white/5 flex flex-col p-8 fixed h-full bg-[#0c0c1e] z-20">
        <div className="flex items-center gap-4 mb-16 px-2">
          <div className="group relative">
            <div className="w-10 h-10 rounded-2xl bg-gradient-to-tr from-brand-purple to-brand-cyan p-0.5 shadow-[0_0_20px_rgba(168,85,247,0.3)] transition-transform duration-500 group-hover:rotate-12">
              <div className="w-full h-full bg-[#0c0c1e] rounded-[14px] flex items-center justify-center">
                <Rocket className="w-5 h-5 text-white" />
              </div>
            </div>
          </div>
          <div className="flex flex-col">
            <h1 className="font-black text-xl tracking-tight leading-none">Discovery</h1>
            <span className="text-[10px] text-zinc-500 font-bold uppercase tracking-[0.2em] mt-1">Intelligence</span>
          </div>
        </div>

        <nav className="flex flex-col gap-2">
          <SidebarItem icon={LayoutDashboard} label="Dashboard" active={view === 'dashboard'} onClick={() => setView('dashboard')} />
          <SidebarItem icon={FolderKanban} label="Projects" active={view === 'projects'} onClick={() => setView('projects')} />
          <SidebarItem icon={BarChart3} label="Analytics" active={view === 'analytics'} onClick={() => setView('analytics')} />
          <SidebarItem icon={Compass} label="Discovery" active={view === 'discovery'} onClick={() => setView('discovery')} />
        </nav>

        <div className="mt-auto flex flex-col gap-2 pt-8 border-t border-white/5">
          <SidebarItem icon={Settings} label="Settings" active={view === 'settings'} onClick={() => setView('settings')} />
          <div className="mt-6 flex items-center gap-4 px-4 py-4 rounded-3xl bg-white/5 border border-white/10 group cursor-pointer hover:bg-white/10 transition-colors">
            <div className="relative">
              <div className="w-10 h-10 rounded-full bg-gradient-to-tr from-brand-purple/40 to-brand-cyan/40 border border-white/20 p-0.5">
                <div className="w-full h-full rounded-full bg-zinc-900 flex items-center justify-center overflow-hidden">
                  <Users className="w-5 h-5 text-zinc-400 group-hover:scale-110 transition-transform" />
                </div>
              </div>
              <div className="absolute -bottom-0.5 -right-0.5 w-3.5 h-3.5 rounded-full bg-emerald-500 border-2 border-[#0c0c1e]" />
            </div>
            <div className="flex flex-col">
              <span className="text-xs font-black text-zinc-100 uppercase tracking-widest leading-none">Joel O.</span>
              <span className="text-[9px] text-zinc-500 font-bold mt-1.5 uppercase">Elite Explorer</span>
            </div>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="ml-72 flex-1 p-12 pb-32 min-h-screen relative">
        <header className="flex items-center justify-between mb-16">
          <div className="flex items-center gap-6">
            <div className="relative group w-80">
              <Search className="w-4 h-4 absolute left-4 top-1/2 -translate-y-1/2 text-zinc-500 group-focus-within:text-brand-cyan transition-colors" />
              <input
                type="text"
                placeholder="Search repository, tokens, tags..."
                className="bg-white/5 border border-white/10 rounded-2xl py-3 pl-12 pr-4 text-xs font-medium focus:outline-none focus:border-brand-cyan/50 focus:ring-4 focus:ring-brand-cyan/5 transition-all w-full leading-none"
              />
            </div>
          </div>
          <div className="flex items-center gap-4">
            <button
              onClick={fetchData}
              disabled={loading}
              className="flex items-center gap-2 bg-brand-purple/10 text-brand-purple border border-brand-purple/20 font-bold text-[10px] uppercase tracking-widest px-6 py-3 rounded-2xl hover:bg-brand-purple/20 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <RefreshCw className={cn("w-3 h-3", loading && "animate-spin")} />
              Refresh
            </button>
            <button className="flex items-center gap-2 bg-[#0c0c1e] text-zinc-400 border border-white/10 font-bold text-[10px] uppercase tracking-widest px-6 py-3 rounded-2xl hover:text-white hover:bg-white/5 transition-all">
              <Activity className="w-3 h-3" />
              Live Feed
            </button>
            <button className="bg-white text-black font-black text-[10px] uppercase tracking-widest px-6 py-3 rounded-2xl hover:scale-105 active:scale-95 transition-all shadow-[0_0_20px_rgba(255,255,255,0.2)]">
              Sign Out
            </button>
          </div>
        </header>

        <AnimatePresence mode="wait">
          {view === 'dashboard' && (
            <DashboardView
              key="dashboard"
              stats={stats}
              projects={projects}
              loading={loading}
              activeTab={activeTab}
              setActiveTab={setActiveTab}
            />
          )}
          {view === 'projects' && <ProjectsView key="projects" projects={projects} loading={loading} />}
          {view === 'analytics' && <AnalyticsView key="analytics" stats={stats} projects={projects} />}
          {view === 'discovery' && <DiscoveryView key="discovery" projects={projects} />}
        </AnimatePresence>
      </main>
    </div>
  );
}
