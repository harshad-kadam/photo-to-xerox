import React from 'react';
import { Printer, Lock, Zap, FileText, CreditCard, Layers, Sparkles } from 'lucide-react';
import { Language, TabMode } from '../types/xerox';
import { TRANSLATIONS } from '../i18n/translations';

interface HeaderProps {
  language: Language;
  onLanguageChange: (lang: Language) => void;
  activeTab: TabMode;
  onTabChange: (tab: TabMode) => void;
}

export const Header: React.FC<HeaderProps> = ({
  language,
  onLanguageChange,
  activeTab,
  onTabChange,
}) => {
  const t = TRANSLATIONS[language];

  const tabs: { id: TabMode; label: string; icon: React.ReactNode }[] = [
    { id: 'convert', label: t.tabs.convert, icon: <FileText className="w-4 h-4" /> },
    { id: 'id_card', label: t.tabs.id_card, icon: <CreditCard className="w-4 h-4" /> },
    { id: 'binder', label: t.tabs.binder, icon: <Layers className="w-4 h-4" /> },
    { id: 'note_cleaner', label: t.tabs.note_cleaner, icon: <Sparkles className="w-4 h-4" /> },
  ];

  return (
    <header className="bg-gradient-to-r from-[#0f1c34] via-[#152645] to-[#192d52] text-white shadow-lg">
      <div className="max-w-[1440px] mx-auto px-4 sm:px-6 pt-3 pb-0">
        <div className="flex flex-wrap items-center justify-between gap-3 pb-3">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-blue-500/20 border border-blue-400/30 flex items-center justify-center">
              <Printer className="w-6 h-6 text-blue-300" />
            </div>
            <div>
              <h1 className="text-lg sm:text-xl font-bold tracking-tight">
                XeroxPrep AI <span className="text-blue-300 font-medium">/ SmartXerox</span>
              </h1>
              <p className="text-xs text-slate-300">{t.subtitle}</p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium bg-emerald-500/15 text-emerald-300 border border-emerald-400/30">
              <Lock className="w-3.5 h-3.5" />
              {t.privateBadge}
            </span>
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium bg-amber-500/15 text-amber-300 border border-amber-400/30">
              <Zap className="w-3.5 h-3.5" />
              {t.whatsappBadge}
            </span>
            <select
              aria-label="Language"
              value={language}
              onChange={(e) => onLanguageChange(e.target.value as Language)}
              className="bg-slate-800/80 border border-slate-600 text-xs rounded-full px-3 py-1 text-slate-100 focus:outline-none focus:ring-2 focus:ring-blue-400"
            >
              <option value="en">Language: English</option>
              <option value="hi">भाषा: हिन्दी</option>
              <option value="mr">भाषा: मराठी</option>
            </select>
          </div>
        </div>

        <nav className="flex items-end gap-1 overflow-x-auto no-scrollbar">
          {tabs.map((tab) => {
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                onClick={() => onTabChange(tab.id)}
                className={`inline-flex items-center gap-2 px-4 py-2.5 text-xs sm:text-sm font-medium rounded-t-lg transition-colors whitespace-nowrap ${
                  isActive
                    ? 'bg-slate-100 text-slate-900 shadow-sm'
                    : 'bg-slate-800/50 text-slate-300 hover:bg-slate-800 hover:text-white'
                }`}
              >
                {tab.icon}
                {tab.label}
              </button>
            );
          })}
        </nav>
      </div>
    </header>
  );
};
