import Link from 'next/link'
import { useRouter } from 'next/router'
import PageHeader from './PageHeader'
import {
  Settings,
  Activity,
  AlertTriangle,
  TrendingUp,
  Bot,
  Code,
  Shield,
  Home
} from 'lucide-react'

interface LayoutProps {
  children: React.ReactNode;
  title?: string;
  breadcrumbs?: Array<{ label: string; href?: string }>;
}

const Layout = ({ children, title, breadcrumbs = [] }: LayoutProps) => {
  const router = useRouter();

  // Auto-generate title and breadcrumbs if not provided
  const getPageInfo = () => {
    const path = router.pathname;
    const segments = path.split('/').filter(Boolean);

    if (title && breadcrumbs.length > 0) {
      return { pageTitle: title, pageBreadcrumbs: breadcrumbs };
    }

    let pageTitle = 'Dashboard';
    let pageBreadcrumbs: Array<{ label: string; href?: string }> = [];

    switch (router.pathname) {
      case '/':
        pageTitle = 'Dashboard';
        pageBreadcrumbs = [{ label: 'Dashboard' }];
        break;
      case '/config':
        pageTitle = 'Configuration';
        pageBreadcrumbs = [{ label: 'Configuration' }];
        break;
      case '/pipeline':
        pageTitle = 'Data Pipeline';
        pageBreadcrumbs = [{ label: 'Data Pipeline' }];
        break;
      case '/monitoring':
        pageTitle = 'Monitoring';
        pageBreadcrumbs = [{ label: 'Monitoring' }];
        break;
      case '/devops-assistant':
        pageTitle = 'DevOps Assistant';
        pageBreadcrumbs = [{ label: 'DevOps Assistant' }];
        break;
      case '/sre-assistant':
        pageTitle = 'SRE Assistant';
        pageBreadcrumbs = [{ label: 'SRE Assistant' }];
        break;
      case '/automation':
        pageTitle = 'Automation';
        pageBreadcrumbs = [{ label: 'Automation' }];
        break;
      default:
        pageTitle = segments[0] ? segments[0].charAt(0).toUpperCase() + segments[0].slice(1) : 'Dashboard';
        if (segments.length > 0) {
          pageBreadcrumbs = [{ label: pageTitle }];
        } else {
          pageBreadcrumbs = [{ label: 'Dashboard' }];
        }
    }

    return { pageTitle, pageBreadcrumbs };
  };

  const { pageTitle, pageBreadcrumbs } = getPageInfo();

  const navigation = [
    { name: 'Dashboard', href: '/', icon: Home, color: 'text-blue-600 dark:text-blue-400' },
    { name: 'Configuration', href: '/config', icon: Settings, color: 'text-slate-600 dark:text-slate-400' },
    { name: 'Data Pipeline', href: '/pipeline', icon: Activity, color: 'text-emerald-600 dark:text-emerald-400' },
    { name: 'Monitoring', href: '/monitoring', icon: AlertTriangle, color: 'text-amber-600 dark:text-amber-400' },
    { name: 'DevOps Assistant', href: '/devops-assistant', icon: Code, color: 'text-purple-600 dark:text-purple-400' },
    { name: 'SRE Assistant', href: '/sre-assistant', icon: Bot, color: 'text-indigo-600 dark:text-indigo-400' },
    { name: 'Automation', href: '/automation', icon: TrendingUp, color: 'text-cyan-600 dark:text-cyan-400' },
  ];

  const isActive = (href: string) => {
    if (href === '/') return router.pathname === '/';
    return router.pathname.startsWith(href);
  };

  return (
    <div className="h-screen overflow-hidden bg-gradient-to-br from-slate-50 via-blue-50/30 to-indigo-50/20 dark:from-slate-900 dark:via-slate-800 dark:to-slate-900">
      {/* Sidebar */}
      <div className="fixed inset-y-0 left-0 w-64 bg-white/95 dark:bg-slate-900/95 backdrop-blur-lg shadow-xl border-r border-slate-200/60 dark:border-slate-700/60">
        <div className="flex flex-col h-full">
          {/* Logo */}
          <div className="flex items-center px-6 py-6 border-b border-slate-200/60 dark:border-slate-700/60">
            <div className="bg-gradient-to-r from-blue-600 to-indigo-600 p-3 rounded-xl mr-3 shadow-lg">
              <Shield className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-lg font-bold bg-gradient-to-r from-slate-900 to-slate-700 dark:from-white dark:to-slate-300 bg-clip-text text-transparent">
                AIOps Assistant
              </h1>
              <p className="text-xs text-slate-500 dark:text-slate-400 font-medium">Enterprise Platform</p>
            </div>
          </div>

          {/* Navigation */}
          <nav className="flex-1 px-4 py-6 space-y-2 overflow-y-auto">
            {navigation.map((item) => {
              const Icon = item.icon;
              const active = isActive(item.href);

              return (
                <Link
                  key={item.name}
                  href={item.href}
                  className={`group flex items-center px-4 py-3 text-sm font-semibold rounded-xl transition-all duration-200 ${
                    active
                      ? 'bg-gradient-to-r from-blue-50 to-indigo-50 dark:from-blue-900/50 dark:to-indigo-900/50 text-blue-700 dark:text-blue-300 border border-blue-200/50 dark:border-blue-700/50 shadow-sm'
                      : 'text-slate-600 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800 hover:text-slate-900 dark:hover:text-slate-300'
                  }`}
                >
                  <Icon className={`w-5 h-5 mr-3 ${active ? 'text-blue-600 dark:text-blue-400' : item.color} group-hover:scale-110 transition-transform`} />
                  {item.name}
                </Link>
              );
            })}
          </nav>
        </div>
      </div>

      {/* Main content */}
      <div className="ml-64">
        {/* Fixed Header */}
        <div className="fixed top-0 right-0 left-64 z-30">
          <PageHeader
            title={pageTitle}
            breadcrumbs={pageBreadcrumbs}
          />
        </div>

        {/* Page Content with top padding for fixed header */}
        <div className="h-screen pt-20 overflow-y-auto">
          {children}
        </div>
      </div>
    </div>
  );
};

export default Layout;