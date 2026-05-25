import { Injectable, signal, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { environment } from '../environments/environment';

export type Language = 'en' | 'es' | 'fr' | 'de' | 'jm' | 'zh' | 'pt' | 'ar' | 'hi' | 'ja';

export interface LanguageInfo {
  code: Language;
  name: string;
  flag: string;
  nativeName: string;
  rtl?: boolean;
}

interface Translations {
  [key: string]: string | { [key: string]: string };
}

@Injectable({
  providedIn: 'root'
})
export class TranslationService {
  private http = inject(HttpClient);
  private readonly LANG_KEY = 'jamaica-care-lang';
  
  // Supported languages - MUST be defined before getStoredLang() is called
  readonly languages: LanguageInfo[] = [
    { code: 'en', name: 'English', flag: '🇬🇧', nativeName: 'English' },
    { code: 'es', name: 'Spanish', flag: '🇪🇸', nativeName: 'Español' },
    { code: 'fr', name: 'French', flag: '🇫🇷', nativeName: 'Français' },
    { code: 'de', name: 'German', flag: '🇩🇪', nativeName: 'Deutsch' },
    { code: 'jm', name: 'Jamaican Patois', flag: '🇯🇲', nativeName: 'Patwa' },
    { code: 'zh', name: 'Chinese', flag: '🇨🇳', nativeName: '中文' },
    { code: 'pt', name: 'Portuguese', flag: '🇧🇷', nativeName: 'Português' },
    { code: 'ar', name: 'Arabic', flag: '🇸🇦', nativeName: 'العربية', rtl: true },
    { code: 'hi', name: 'Hindi', flag: '🇮🇳', nativeName: 'हिन्दी' },
    { code: 'ja', name: 'Japanese', flag: '🇯🇵', nativeName: '日本語' }
  ];
  
  // These signals MUST be defined AFTER languages array
  currentLang = signal<Language>(this.getStoredLang());
  translations = signal<Translations>({});
  isLoading = signal(false);
  
  private defaultTranslations: { [lang: string]: Translations } = {
    en: {
      // Navigation
      nav_home: 'Home',
      nav_about: 'About',
      nav_volunteer: 'Volunteer',
      nav_contact: 'Contact',
      nav_community: 'Community',
      nav_leaderboard: 'Leaderboard',
      nav_donate: 'Donate',
      nav_login: 'Login',
      nav_register: 'Register',
      nav_profile: 'Profile',
      nav_logout: 'Logout',
      nav_live_map: 'Live Map',
      nav_pricing: 'Pricing',
      nav_corporate: 'Corporate',
      
      // Dashboard
      user_dashboard: 'User Dashboard',
      volunteer_dashboard: 'Volunteer Dashboard',
      admin_dashboard: 'Admin Dashboard',
      volunteer_offers: 'My Volunteer Offers',
      background_check: 'Background Check',
      
      // Common
      welcome: 'Welcome to Jamaica Care',
      help_needed: 'Help Needed',
      volunteer: 'Volunteer',
      user: 'User',
      create_request: 'Create Request',
      my_requests: 'My Requests',
      my_offers: 'My Offers',
      profile: 'Profile',
      settings: 'Settings',
      logout: 'Sign Out',
      login: 'Login',
      register: 'Register',
      email: 'Email',
      password: 'Password',
      name: 'Name',
      submit: 'Submit',
      cancel: 'Cancel',
      save: 'Save',
      delete: 'Delete',
      edit: 'Edit',
      view: 'View',
      search: 'Search',
      filter: 'Filter',
      loading: 'Loading...',
      free: 'Free',
      
      // Services section
      our_services: 'Our Core Services',
      services_subtitle: 'Supporting Jamaicans with care, compassion, and community',
      request_assistance: 'Request Assistance',
      request_assistance_desc: 'Get the support you need with ease. Submit help requests and get connected with verified volunteers.',
      volunteer_desc: 'Make a difference by offering your time and skills to assist those in your community.',
      donate_desc: 'Support our mission and help us expand services to all corners of Jamaica.',
      offers_opportunities: 'Offers & Opportunities',
      offers_opportunities_desc: 'Discover various offers, resources, and programs tailored to your specific needs.',
      
      // Features section
      island_wide_coverage: 'Island-Wide Coverage',
      support_personal: 'Support that feels personal',
      support_personal_desc: 'Jamaica Care brings neighbors together with real-time location matching, guided requests, and clear communication between users and volunteers - from Kingston to Montego Bay.',
      feature_1: 'Verified volunteer profiles and fast responses',
      feature_2: 'Location-aware requests for timely help',
      feature_3: 'Clear status tracking for each request',
      feature_4: 'Coverage across all 14 parishes',
      explore_requests: 'Explore Requests',
      
      // Videos section
      watch_learn: 'Watch & Learn',
      disability_awareness: 'Disability Awareness in Jamaica',
      disability_awareness_desc: 'Learn about disability rights, inclusion, and community support in Jamaica',
      
      // CTA sections
      support_mission: 'Support Our Mission',
      support_mission_desc: 'Your donation helps us reach more Jamaicans in need. Every contribution makes a difference.',
      join_community: 'Join the Jamaica Care community today',
      join_community_desc: 'Together, we can build a more inclusive and supportive Jamaica.',
      join_community_btn: 'Join the Community',
      go_premium: 'Go Premium',
      
      // Status
      status_pending: 'Pending',
      status_accepted: 'Accepted',
      status_completed: 'Completed',
      status_cancelled: 'Cancelled',
      
      // Home page
      hero_title: 'Empowering Abilities, Creating Possibilities',
      hero_subtitle: 'Connecting people with disabilities to the support and opportunities they deserve across all 14 parishes of Jamaica.',
      join_now: 'Join Now',
      request_help: 'Request Help',
      become_volunteer: 'Become a Volunteer',
      view_offers: 'View Offers',
      people_helped: 'People Helped',
      active_volunteers: 'Active Volunteers',
      parishes_covered: 'Parishes Covered',
      
      // Volunteer page
      volunteer_title: 'Become a Volunteer',
      volunteer_subtitle: 'No fees. No subscriptions. Just you making a difference in someone\'s life.',
      signup_free: 'Sign Up Free',
      how_it_works: 'How Volunteering Works',
      
      // Donate
      donate_title: 'Support Our Mission',
      donate_subtitle: 'Your donation helps us connect more Jamaicans to vital support services.',
      donate_now: 'Donate Now',
      monthly_giving: 'Monthly Giving',
      sponsor_parish: 'Sponsor a Parish',
      
      // Settings
      dark_mode: 'Dark Mode',
      light_mode: 'Light Mode',
      language: 'Language',
      messages: 'Messages',
      calendar: 'Calendar',
      export: 'Export'
    },
    es: {
      nav_home: 'Inicio',
      nav_about: 'Acerca de',
      nav_volunteer: 'Voluntario',
      nav_contact: 'Contacto',
      nav_community: 'Comunidad',
      nav_leaderboard: 'Clasificación',
      nav_donate: 'Donar',
      nav_login: 'Iniciar sesión',
      nav_register: 'Registrarse',
      nav_profile: 'Perfil',
      nav_logout: 'Cerrar sesión',
      nav_live_map: 'Mapa en Vivo',
      nav_pricing: 'Precios',
      nav_corporate: 'Empresas',
      user_dashboard: 'Panel de Usuario',
      volunteer_dashboard: 'Panel de Voluntario',
      admin_dashboard: 'Panel de Admin',
      volunteer_offers: 'Mis Ofertas de Voluntario',
      background_check: 'Verificación de Antecedentes',
      welcome: 'Bienvenido a Jamaica Care',
      help_needed: 'Ayuda Necesaria',
      volunteer: 'Voluntario',
      user: 'Usuario',
      create_request: 'Crear Solicitud',
      my_requests: 'Mis Solicitudes',
      my_offers: 'Mis Ofertas',
      profile: 'Perfil',
      settings: 'Configuración',
      logout: 'Cerrar sesión',
      login: 'Iniciar sesión',
      register: 'Registrarse',
      email: 'Correo',
      password: 'Contraseña',
      name: 'Nombre',
      submit: 'Enviar',
      cancel: 'Cancelar',
      save: 'Guardar',
      delete: 'Eliminar',
      edit: 'Editar',
      view: 'Ver',
      search: 'Buscar',
      filter: 'Filtrar',
      loading: 'Cargando...',
      free: 'Gratis',
      messages: 'Mensajes',
      calendar: 'Calendario',
      hero_title: 'Empoderando Habilidades, Creando Posibilidades',
      hero_subtitle: 'Conectando personas con discapacidades al apoyo que merecen.',
      join_now: 'Únete Ahora',
      request_help: 'Solicitar Ayuda',
      become_volunteer: 'Ser Voluntario',
      people_helped: 'Personas Ayudadas',
      active_volunteers: 'Voluntarios Activos',
      parishes_covered: 'Parroquias Cubiertas',
      volunteer_title: 'Conviértete en Voluntario',
      volunteer_subtitle: 'Sin tarifas. Sin suscripciones. Solo tú haciendo la diferencia.',
      signup_free: 'Regístrate Gratis',
      donate_title: 'Apoya Nuestra Misión',
      donate_now: 'Donar Ahora',
      dark_mode: 'Modo Oscuro',
      light_mode: 'Modo Claro',
      language: 'Idioma',
      // Services
      our_services: 'Nuestros Servicios',
      services_subtitle: 'Apoyando a los jamaicanos con cuidado, compasión y comunidad',
      request_assistance: 'Solicitar Asistencia',
      request_assistance_desc: 'Obtén el apoyo que necesitas fácilmente. Envía solicitudes de ayuda y conéctate con voluntarios verificados.',
      volunteer_desc: 'Marca la diferencia ofreciendo tu tiempo y habilidades para ayudar a tu comunidad.',
      offers_opportunities: 'Ofertas y Oportunidades',
      offers_opportunities_desc: 'Descubre ofertas, recursos y programas adaptados a tus necesidades.',
      view_offers: 'Ver Ofertas',
      // Features
      island_wide_coverage: 'Cobertura en Toda la Isla',
      support_personal: 'Apoyo que se siente personal',
      support_personal_desc: 'Jamaica Care conecta vecinos con ubicación en tiempo real, solicitudes guiadas y comunicación clara - desde Kingston hasta Montego Bay.',
      feature_1: 'Perfiles de voluntarios verificados y respuestas rápidas',
      feature_2: 'Solicitudes con reconocimiento de ubicación',
      feature_3: 'Seguimiento claro del estado de cada solicitud',
      feature_4: 'Cobertura en las 14 parroquias',
      explore_requests: 'Explorar Solicitudes',
      // Videos
      watch_learn: 'Mira y Aprende',
      disability_awareness: 'Conciencia sobre Discapacidad en Jamaica',
      disability_awareness_desc: 'Aprende sobre derechos de discapacidad, inclusión y apoyo comunitario',
      // CTA
      support_mission: 'Apoya Nuestra Misión',
      support_mission_desc: 'Tu donación ayuda a llegar a más jamaicanos necesitados. Cada contribución hace la diferencia.',
      join_community: 'Únete a la comunidad Jamaica Care hoy',
      join_community_desc: 'Juntos podemos construir una Jamaica más inclusiva y solidaria.',
      join_community_btn: 'Unirse a la Comunidad',
      go_premium: 'Ir Premium'
    },
    fr: {
      nav_home: 'Accueil',
      nav_about: 'À propos',
      nav_volunteer: 'Bénévole',
      nav_contact: 'Contact',
      nav_community: 'Communauté',
      nav_donate: 'Faire un don',
      nav_login: 'Connexion',
      nav_register: 'S\'inscrire',
      welcome: 'Bienvenue à Jamaica Care',
      volunteer: 'Bénévole',
      login: 'Connexion',
      register: 'S\'inscrire',
      submit: 'Soumettre',
      cancel: 'Annuler',
      save: 'Enregistrer',
      loading: 'Chargement...',
      free: 'Gratuit',
      hero_title: 'Autonomiser les Capacités, Créer des Possibilités',
      join_now: 'Rejoignez-nous',
      become_volunteer: 'Devenir Bénévole',
      people_helped: 'Personnes Aidées',
      volunteer_title: 'Devenez Bénévole',
      signup_free: 'Inscription Gratuite',
      donate_title: 'Soutenez Notre Mission',
      donate_now: 'Faire un Don',
      dark_mode: 'Mode Sombre',
      light_mode: 'Mode Clair',
      language: 'Langue'
    },
    de: {
      nav_home: 'Startseite',
      nav_about: 'Über uns',
      nav_volunteer: 'Freiwillig',
      nav_contact: 'Kontakt',
      nav_donate: 'Spenden',
      nav_login: 'Anmelden',
      welcome: 'Willkommen bei Jamaica Care',
      volunteer: 'Freiwilliger',
      login: 'Anmelden',
      register: 'Registrieren',
      submit: 'Absenden',
      cancel: 'Abbrechen',
      loading: 'Laden...',
      free: 'Kostenlos',
      hero_title: 'Fähigkeiten Stärken, Möglichkeiten Schaffen',
      become_volunteer: 'Freiwilliger Werden',
      people_helped: 'Menschen Geholfen',
      donate_now: 'Jetzt Spenden',
      dark_mode: 'Dunkelmodus',
      language: 'Sprache'
    },
    jm: {
      nav_home: 'Home',
      nav_about: 'Bout Wi',
      nav_volunteer: 'Helpa',
      nav_contact: 'Link Wi',
      nav_community: 'Community',
      nav_donate: 'Gi Support',
      nav_login: 'Log Een',
      nav_register: 'Sign Up',
      nav_live_map: 'Live Map',
      nav_pricing: 'Prices',
      nav_corporate: 'Business',
      nav_leaderboard: 'Top Helpas',
      user_dashboard: 'Yooza Dashboard',
      volunteer_dashboard: 'Helpa Dashboard',
      admin_dashboard: 'Admin Dashboard',
      volunteer_offers: 'Mi Helpa Offers',
      background_check: 'Background Check',
      welcome: 'Weh Gwaan! Welcome to Jamaica Care',
      help_needed: 'Help Need',
      volunteer: 'Voluntia',
      user: 'Yooza',
      create_request: 'Mek Request',
      my_requests: 'Mi Requests',
      my_offers: 'Mi Offers',
      profile: 'Profile',
      settings: 'Settings',
      logout: 'Log Out',
      login: 'Log Een',
      register: 'Sign Up',
      email: 'Email',
      password: 'Password',
      name: 'Name',
      submit: 'Sen Eet',
      cancel: 'Cancel',
      save: 'Save',
      delete: 'Dash Weh',
      edit: 'Change Eet',
      view: 'Look Pon',
      search: 'Search',
      filter: 'Filter',
      loading: 'Loading...',
      free: 'Free',
      messages: 'Messages',
      calendar: 'Calendar',
      hero_title: 'Mek Everybody Strong, Mek Tings Possible',
      hero_subtitle: 'Wi a connect people wid disability to di help dem deserve cross all 14 parish.',
      join_now: 'Join Wi Now',
      request_help: 'Ask Fi Help',
      become_volunteer: 'Become A Helpa',
      people_helped: 'People Wi Help',
      active_volunteers: 'Active Helpas',
      parishes_covered: 'Parish Wi Cover',
      volunteer_title: 'Become A Helpa',
      volunteer_subtitle: 'No money. No subscription. Just yuh mekkin a difference.',
      signup_free: 'Sign Up Free',
      donate_title: 'Support Di Mission',
      donate_now: 'Donate Now',
      dark_mode: 'Dark Mode',
      light_mode: 'Light Mode',
      language: 'Language',
      // Services
      our_services: 'Wi Core Services',
      services_subtitle: 'Supportin Jamaicans wid care, compassion, an community',
      request_assistance: 'Ask Fi Help',
      request_assistance_desc: 'Get di support yuh need easy. Submit help request an get connected wid verified helpas.',
      volunteer_desc: 'Mek a difference by offerin yuh time an skills fi help people inna yuh community.',
      offers_opportunities: 'Offers & Opportunity',
      offers_opportunities_desc: 'Discover offers, resources, an programs fi yuh specific needs.',
      view_offers: 'Look Pon Offers',
      // Features
      island_wide_coverage: 'All Cross Di Island',
      support_personal: 'Support dat feel personal',
      support_personal_desc: 'Jamaica Care bring neighbas togeda wid real-time location, guided requests, an clear communication - from Kingston to Mobay.',
      feature_1: 'Verified helpa profiles an fast response',
      feature_2: 'Location-aware request fi timely help',
      feature_3: 'Clear status tracking fi each request',
      feature_4: 'Coverage cross all 14 parish',
      explore_requests: 'Explore Requests',
      // Videos
      watch_learn: 'Watch an Learn',
      disability_awareness: 'Disability Awareness inna Jamaica',
      disability_awareness_desc: 'Learn bout disability rights, inclusion, an community support inna Jamaica',
      // CTA
      support_mission: 'Support Di Mission',
      support_mission_desc: 'Yuh donation help wi reach more Jamaicans who need help. Every contribution mek a difference.',
      join_community: 'Join di Jamaica Care community today',
      join_community_desc: 'Togeda wi can build a more inclusive an supportive Jamaica.',
      join_community_btn: 'Join Di Community',
      go_premium: 'Go Premium'
    },
    zh: {
      nav_home: '首页',
      nav_about: '关于我们',
      nav_volunteer: '志愿者',
      nav_contact: '联系我们',
      nav_donate: '捐赠',
      welcome: '欢迎来到牙买加关怀',
      volunteer: '志愿者',
      login: '登录',
      register: '注册',
      submit: '提交',
      cancel: '取消',
      loading: '加载中...',
      free: '免费',
      hero_title: '赋能能力，创造可能',
      become_volunteer: '成为志愿者',
      people_helped: '帮助人数',
      donate_now: '立即捐赠',
      language: '语言'
    },
    pt: {
      nav_home: 'Início',
      nav_volunteer: 'Voluntário',
      nav_donate: 'Doar',
      welcome: 'Bem-vindo ao Jamaica Care',
      volunteer: 'Voluntário',
      login: 'Entrar',
      register: 'Registrar',
      loading: 'Carregando...',
      free: 'Grátis',
      hero_title: 'Capacitando Habilidades, Criando Possibilidades',
      become_volunteer: 'Seja Voluntário',
      donate_now: 'Doar Agora',
      language: 'Idioma'
    },
    ar: {
      nav_home: 'الرئيسية',
      nav_volunteer: 'متطوع',
      nav_donate: 'تبرع',
      welcome: 'مرحباً بكم في جامايكا كير',
      volunteer: 'متطوع',
      login: 'تسجيل الدخول',
      register: 'تسجيل',
      loading: 'جاري التحميل...',
      free: 'مجاني',
      hero_title: 'تمكين القدرات، خلق الإمكانيات',
      become_volunteer: 'كن متطوعاً',
      donate_now: 'تبرع الآن',
      language: 'اللغة'
    },
    hi: {
      nav_home: 'होम',
      nav_volunteer: 'स्वयंसेवक',
      nav_donate: 'दान करें',
      welcome: 'जमैका केयर में आपका स्वागत है',
      volunteer: 'स्वयंसेवक',
      login: 'लॉग इन',
      register: 'रजिस्टर',
      loading: 'लोड हो रहा है...',
      free: 'मुफ्त',
      hero_title: 'क्षमताओं को सशक्त बनाना, संभावनाएं बनाना',
      become_volunteer: 'स्वयंसेवक बनें',
      donate_now: 'अभी दान करें',
      language: 'भाषा'
    },
    ja: {
      nav_home: 'ホーム',
      nav_volunteer: 'ボランティア',
      nav_donate: '寄付',
      welcome: 'ジャマイカケアへようこそ',
      volunteer: 'ボランティア',
      login: 'ログイン',
      register: '登録',
      loading: '読み込み中...',
      free: '無料',
      hero_title: '能力を高め、可能性を創造する',
      become_volunteer: 'ボランティアになる',
      donate_now: '今すぐ寄付',
      language: '言語'
    }
  };
  
  constructor() {
    this.loadTranslations(this.currentLang());
  }
  
  private getStoredLang(): Language {
    if (typeof localStorage !== 'undefined') {
      const stored = localStorage.getItem(this.LANG_KEY) as Language;
      if (this.languages.some(l => l.code === stored)) {
        return stored;
      }
    }
    return 'en';
  }
  
  setLanguage(lang: Language): void {
    this.currentLang.set(lang);
    if (typeof localStorage !== 'undefined') {
      localStorage.setItem(this.LANG_KEY, lang);
    }
    this.loadTranslations(lang);
    
    // Update document direction for RTL languages
    const langInfo = this.languages.find(l => l.code === lang);
    if (typeof document !== 'undefined') {
      document.documentElement.dir = langInfo?.rtl ? 'rtl' : 'ltr';
      document.documentElement.lang = lang;
    }
  }
  
  private loadTranslations(lang: Language): void {
    this.isLoading.set(true);
    
    // Use local translations
    this.translations.set(this.defaultTranslations[lang] || this.defaultTranslations['en']);
    this.isLoading.set(false);
  }
  
  t(key: string): string {
    const trans = this.translations();
    return (trans[key] as string) || key;
  }
  
  getCurrentLanguageInfo(): LanguageInfo | undefined {
    return this.languages.find(l => l.code === this.currentLang());
  }
  
  get isJamaican(): boolean {
    return this.currentLang() === 'jm';
  }
  
  get isRTL(): boolean {
    const lang = this.languages.find(l => l.code === this.currentLang());
    return lang?.rtl || false;
  }
}
