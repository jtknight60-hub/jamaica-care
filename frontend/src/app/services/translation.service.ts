import { Injectable, signal } from '@angular/core';

export type Language = 'en' | 'es' | 'fr' | 'de' | 'jm' | 'zh' | 'pt' | 'ar' | 'hi' | 'ja';
export type Translations = { [key: string]: string };

export interface LanguageInfo {
  code: Language;
  name: string;
  flag: string;
  nativeName: string;
  rtl?: boolean;
}

@Injectable({
  providedIn: 'root'
})
export class TranslationService {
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
  
  currentLang = signal<Language>(this.getStoredLang());
  translations = signal<Translations>({});
  isLoading = signal(false);
  
  private allTranslations: { [lang: string]: Translations } = {
    // ==================== ENGLISH ====================
    en: {
      // Navigation
      nav_home: 'Home', nav_about: 'About', nav_volunteer: 'Volunteer', nav_contact: 'Contact',
      nav_community: 'Community', nav_leaderboard: 'Leaderboard', nav_donate: 'Donate',
      nav_login: 'Login', nav_register: 'Register', nav_profile: 'Profile', nav_logout: 'Logout',
      nav_live_map: 'Live Map', nav_pricing: 'Pricing', nav_corporate: 'Corporate',
      
      // Dashboard
      user_dashboard: 'User Dashboard', volunteer_dashboard: 'Volunteer Dashboard',
      admin_dashboard: 'Admin Dashboard', volunteer_offers: 'My Volunteer Offers',
      background_check: 'Background Check', my_requests: 'My Requests', my_offers: 'My Offers',
      
      // Common
      welcome: 'Welcome to Jamaica Care', help_needed: 'Help Needed', volunteer: 'Volunteer',
      user: 'User', create_request: 'Create Request', profile: 'Profile', settings: 'Settings',
      logout: 'Sign Out', login: 'Login', register: 'Register', email: 'Email', password: 'Password',
      confirm_password: 'Confirm Password', name: 'Name', full_name: 'Full Name', phone: 'Phone',
      submit: 'Submit', cancel: 'Cancel', save: 'Save', delete: 'Delete', edit: 'Edit',
      view: 'View', search: 'Search', filter: 'Filter', loading: 'Loading...', free: 'Free',
      messages: 'Messages', calendar: 'Calendar', export: 'Export', back: 'Back', next: 'Next',
      previous: 'Previous', close: 'Close', open: 'Open', yes: 'Yes', no: 'No', ok: 'OK',
      
      // Status
      status_pending: 'Pending', status_accepted: 'Accepted', status_completed: 'Completed',
      status_cancelled: 'Cancelled', status_rejected: 'Rejected', status_in_progress: 'In Progress',
      
      // Home Page - Hero
      hero_title: 'Empowering Abilities, Creating Possibilities',
      hero_subtitle: 'Connecting people with disabilities to the support and opportunities they deserve across all 14 parishes of Jamaica.',
      join_now: 'Join Now', request_help: 'Request Help', become_volunteer: 'Become a Volunteer',
      view_offers: 'View Offers', people_helped: 'People Helped', active_volunteers: 'Active Volunteers',
      parishes_covered: 'Parishes Covered', made_in_jamaica: 'Made in Jamaica',
      
      // Home Page - Services
      our_services: 'Our Core Services',
      services_subtitle: 'Supporting Jamaicans with care, compassion, and community',
      request_assistance: 'Request Assistance',
      request_assistance_desc: 'Get the support you need with ease. Submit help requests and get connected with verified volunteers.',
      volunteer_desc: 'Make a difference by offering your time and skills to assist those in your community.',
      donate_desc: 'Support our mission and help us expand services to all corners of Jamaica.',
      offers_opportunities: 'Offers & Opportunities',
      offers_opportunities_desc: 'Discover various offers, resources, and programs tailored to your specific needs.',
      
      // Home Page - Features
      island_wide_coverage: 'Island-Wide Coverage',
      support_personal: 'Support that feels personal',
      support_personal_desc: 'Jamaica Care brings neighbors together with real-time location matching, guided requests, and clear communication between users and volunteers - from Kingston to Montego Bay.',
      feature_1: 'Verified volunteer profiles and fast responses',
      feature_2: 'Location-aware requests for timely help',
      feature_3: 'Clear status tracking for each request',
      feature_4: 'Coverage across all 14 parishes',
      explore_requests: 'Explore Requests',
      
      // Home Page - Videos & CTA
      watch_learn: 'Watch & Learn',
      disability_awareness: 'Disability Awareness in Jamaica',
      disability_awareness_desc: 'Learn about disability rights, inclusion, and community support in Jamaica',
      support_mission: 'Support Our Mission',
      support_mission_desc: 'Your donation helps us reach more Jamaicans in need. Every contribution makes a difference.',
      join_community: 'Join the Jamaica Care community today',
      join_community_desc: 'Together, we can build a more inclusive and supportive Jamaica.',
      join_community_btn: 'Join the Community', go_premium: 'Go Premium',
      
      // About Page
      about_title: 'About Jamaica Care',
      about_subtitle: 'Our mission is to connect people with disabilities to the support they need.',
      our_mission: 'Our Mission', our_vision: 'Our Vision', our_values: 'Our Values',
      mission_text: 'To empower Jamaicans with disabilities by connecting them with compassionate volunteers and essential services across all 14 parishes.',
      vision_text: 'A Jamaica where every person with a disability has equal access to opportunities and support.',
      our_team: 'Our Team', our_story: 'Our Story', contact_us: 'Contact Us',
      
      // Volunteer Page
      volunteer_title: 'Become a Volunteer',
      volunteer_subtitle: 'No fees. No subscriptions. Just you making a difference in someone\'s life.',
      signup_free: 'Sign Up Free', how_it_works: 'How It Works',
      step_1_title: 'Sign Up', step_1_desc: 'Create your free volunteer account in minutes.',
      step_2_title: 'Get Verified', step_2_desc: 'Complete a simple verification process.',
      step_3_title: 'Start Helping', step_3_desc: 'Browse requests and offer your assistance.',
      why_volunteer: 'Why Volunteer?', volunteer_benefits: 'Volunteer Benefits',
      benefit_1: 'Make a real difference in your community',
      benefit_2: 'Flexible scheduling - help when you can',
      benefit_3: 'Earn badges and recognition',
      benefit_4: 'Connect with like-minded people',
      
      // Donate Page
      donate_title: 'Support Our Mission',
      donate_subtitle: 'Your donation helps us connect more Jamaicans to vital support services.',
      donate_now: 'Donate Now', monthly_giving: 'Monthly Giving', sponsor_parish: 'Sponsor a Parish',
      one_time: 'One Time', monthly: 'Monthly', yearly: 'Yearly',
      select_amount: 'Select Amount', custom_amount: 'Custom Amount', enter_amount: 'Enter Amount',
      donor_name: 'Your Name', donor_email: 'Your Email', donor_message: 'Message (Optional)',
      anonymous_donation: 'Make this donation anonymous',
      donate_with_paypal: 'Donate with PayPal', donate_with_card: 'Donate with Card',
      thank_you_donation: 'Thank you for your generous donation!',
      
      // Contact Page
      contact_title: 'Contact Us',
      contact_subtitle: 'We\'re here to help Jamaica\'s community. Reach out anytime!',
      contact_form_title: 'Send us a message', your_name: 'Your Name', your_email: 'Your Email',
      subject: 'Subject', message: 'Message', send_message: 'Send Message',
      message_sent: 'Message sent successfully!', response_time: 'We respond within 1-2 business days.',
      location: 'Location', support_hours: '24/7 Support',
      
      // Login/Register Page
      login_title: 'Welcome Back', login_subtitle: 'Sign in to your account',
      register_title: 'Create Account', register_subtitle: 'Join the Jamaica Care community',
      forgot_password: 'Forgot Password?', remember_me: 'Remember Me',
      dont_have_account: 'Don\'t have an account?', already_have_account: 'Already have an account?',
      sign_up_here: 'Sign up here', sign_in_here: 'Sign in here',
      or_continue_with: 'Or continue with', sign_in_google: 'Sign in with Google',
      account_type: 'Account Type', i_need_help: 'I need help', i_want_to_volunteer: 'I want to volunteer',
      agree_terms: 'I agree to the Terms of Service and Privacy Policy',
      
      // Pricing Page
      pricing_title: 'Choose Your Plan', pricing_subtitle: 'Premium features for dedicated volunteers',
      free_plan: 'Free', premium_plan: 'Premium', enterprise_plan: 'Enterprise',
      per_month: '/month', per_year: '/year', most_popular: 'Most Popular',
      get_started: 'Get Started', current_plan: 'Current Plan', upgrade: 'Upgrade',
      
      // Profile Page
      profile_title: 'Profile Settings', personal_info: 'Personal Information',
      account_settings: 'Account Settings', notification_settings: 'Notification Settings',
      change_password: 'Change Password', update_profile: 'Update Profile',
      upload_photo: 'Upload Photo', remove_photo: 'Remove Photo',
      
      // Footer
      footer_tagline: 'Empowering communities through connection and support for people with disabilities across Jamaica\'s 14 parishes.',
      quick_links: 'Quick Links', get_involved: 'Get Involved', legal: 'Legal',
      terms_of_service: 'Terms of Service', privacy_policy: 'Privacy Policy', disclaimers: 'Disclaimers',
      all_rights_reserved: 'All rights reserved',
      
      // Misc
      dark_mode: 'Dark Mode', light_mode: 'Light Mode', language: 'Language',
      share: 'Share', report: 'Report', verified: 'Verified', unverified: 'Unverified',
      online: 'Online', offline: 'Offline', new: 'New', featured: 'Featured',
      read_more: 'Read More', see_all: 'See All', learn_more: 'Learn More',
      no_results: 'No results found', try_again: 'Try Again', error_occurred: 'An error occurred',
      success: 'Success', error: 'Error', warning: 'Warning', info: 'Info',
      
      // Leaderboard
      leaderboard_title: 'Community Champions',
      leaderboard_subtitle: 'Celebrating our amazing volunteers making a difference across Jamaica',
      top_volunteers: 'Top Volunteers', parish_rankings: 'Parish Rankings',
      filter_by_parish: 'Filter by Parish', all_parishes: 'All Parishes',
      points: 'Points', level: 'Level', rank: 'Rank', requests_completed: 'Requests Completed'
    },
    
    // ==================== SPANISH ====================
    es: {
      // Navigation
      nav_home: 'Inicio', nav_about: 'Acerca de', nav_volunteer: 'Voluntario', nav_contact: 'Contacto',
      nav_community: 'Comunidad', nav_leaderboard: 'Clasificación', nav_donate: 'Donar',
      nav_login: 'Iniciar sesión', nav_register: 'Registrarse', nav_profile: 'Perfil', nav_logout: 'Cerrar sesión',
      nav_live_map: 'Mapa en Vivo', nav_pricing: 'Precios', nav_corporate: 'Empresas',
      
      // Dashboard
      user_dashboard: 'Panel de Usuario', volunteer_dashboard: 'Panel de Voluntario',
      admin_dashboard: 'Panel de Admin', volunteer_offers: 'Mis Ofertas de Voluntario',
      background_check: 'Verificación de Antecedentes', my_requests: 'Mis Solicitudes', my_offers: 'Mis Ofertas',
      
      // Common
      welcome: 'Bienvenido a Jamaica Care', help_needed: 'Ayuda Necesaria', volunteer: 'Voluntario',
      user: 'Usuario', create_request: 'Crear Solicitud', profile: 'Perfil', settings: 'Configuración',
      logout: 'Cerrar sesión', login: 'Iniciar sesión', register: 'Registrarse', email: 'Correo', password: 'Contraseña',
      confirm_password: 'Confirmar Contraseña', name: 'Nombre', full_name: 'Nombre Completo', phone: 'Teléfono',
      submit: 'Enviar', cancel: 'Cancelar', save: 'Guardar', delete: 'Eliminar', edit: 'Editar',
      view: 'Ver', search: 'Buscar', filter: 'Filtrar', loading: 'Cargando...', free: 'Gratis',
      messages: 'Mensajes', calendar: 'Calendario', export: 'Exportar', back: 'Atrás', next: 'Siguiente',
      previous: 'Anterior', close: 'Cerrar', open: 'Abrir', yes: 'Sí', no: 'No', ok: 'OK',
      
      // Status
      status_pending: 'Pendiente', status_accepted: 'Aceptado', status_completed: 'Completado',
      status_cancelled: 'Cancelado', status_rejected: 'Rechazado', status_in_progress: 'En Progreso',
      
      // Home Page - Hero
      hero_title: 'Empoderando Habilidades, Creando Posibilidades',
      hero_subtitle: 'Conectando personas con discapacidades al apoyo y oportunidades que merecen en las 14 parroquias de Jamaica.',
      join_now: 'Únete Ahora', request_help: 'Solicitar Ayuda', become_volunteer: 'Ser Voluntario',
      view_offers: 'Ver Ofertas', people_helped: 'Personas Ayudadas', active_volunteers: 'Voluntarios Activos',
      parishes_covered: 'Parroquias Cubiertas', made_in_jamaica: 'Hecho en Jamaica',
      
      // Home Page - Services
      our_services: 'Nuestros Servicios',
      services_subtitle: 'Apoyando a los jamaicanos con cuidado, compasión y comunidad',
      request_assistance: 'Solicitar Asistencia',
      request_assistance_desc: 'Obtén el apoyo que necesitas fácilmente. Envía solicitudes de ayuda y conéctate con voluntarios verificados.',
      volunteer_desc: 'Marca la diferencia ofreciendo tu tiempo y habilidades para ayudar a tu comunidad.',
      donate_desc: 'Apoya nuestra misión y ayúdanos a expandir servicios a todos los rincones de Jamaica.',
      offers_opportunities: 'Ofertas y Oportunidades',
      offers_opportunities_desc: 'Descubre ofertas, recursos y programas adaptados a tus necesidades específicas.',
      
      // Home Page - Features
      island_wide_coverage: 'Cobertura en Toda la Isla',
      support_personal: 'Apoyo que se siente personal',
      support_personal_desc: 'Jamaica Care conecta vecinos con ubicación en tiempo real, solicitudes guiadas y comunicación clara - desde Kingston hasta Montego Bay.',
      feature_1: 'Perfiles de voluntarios verificados y respuestas rápidas',
      feature_2: 'Solicitudes con reconocimiento de ubicación para ayuda oportuna',
      feature_3: 'Seguimiento claro del estado de cada solicitud',
      feature_4: 'Cobertura en las 14 parroquias',
      explore_requests: 'Explorar Solicitudes',
      
      // Home Page - Videos & CTA
      watch_learn: 'Mira y Aprende',
      disability_awareness: 'Conciencia sobre Discapacidad en Jamaica',
      disability_awareness_desc: 'Aprende sobre derechos de discapacidad, inclusión y apoyo comunitario en Jamaica',
      support_mission: 'Apoya Nuestra Misión',
      support_mission_desc: 'Tu donación ayuda a llegar a más jamaicanos necesitados. Cada contribución hace la diferencia.',
      join_community: 'Únete a la comunidad Jamaica Care hoy',
      join_community_desc: 'Juntos podemos construir una Jamaica más inclusiva y solidaria.',
      join_community_btn: 'Unirse a la Comunidad', go_premium: 'Ir Premium',
      
      // About Page
      about_title: 'Acerca de Jamaica Care',
      about_subtitle: 'Nuestra misión es conectar personas con discapacidades al apoyo que necesitan.',
      our_mission: 'Nuestra Misión', our_vision: 'Nuestra Visión', our_values: 'Nuestros Valores',
      mission_text: 'Empoderar a los jamaicanos con discapacidades conectándolos con voluntarios compasivos y servicios esenciales en las 14 parroquias.',
      vision_text: 'Una Jamaica donde cada persona con discapacidad tenga igual acceso a oportunidades y apoyo.',
      our_team: 'Nuestro Equipo', our_story: 'Nuestra Historia', contact_us: 'Contáctanos',
      
      // Volunteer Page
      volunteer_title: 'Conviértete en Voluntario',
      volunteer_subtitle: 'Sin tarifas. Sin suscripciones. Solo tú haciendo la diferencia en la vida de alguien.',
      signup_free: 'Regístrate Gratis', how_it_works: 'Cómo Funciona',
      step_1_title: 'Regístrate', step_1_desc: 'Crea tu cuenta de voluntario gratuita en minutos.',
      step_2_title: 'Veríficate', step_2_desc: 'Completa un proceso de verificación simple.',
      step_3_title: 'Empieza a Ayudar', step_3_desc: 'Explora solicitudes y ofrece tu asistencia.',
      why_volunteer: '¿Por qué ser Voluntario?', volunteer_benefits: 'Beneficios del Voluntariado',
      benefit_1: 'Haz una diferencia real en tu comunidad',
      benefit_2: 'Horarios flexibles - ayuda cuando puedas',
      benefit_3: 'Gana insignias y reconocimiento',
      benefit_4: 'Conéctate con personas afines',
      
      // Donate Page
      donate_title: 'Apoya Nuestra Misión',
      donate_subtitle: 'Tu donación nos ayuda a conectar más jamaicanos con servicios de apoyo vitales.',
      donate_now: 'Donar Ahora', monthly_giving: 'Donación Mensual', sponsor_parish: 'Patrocinar una Parroquia',
      one_time: 'Una Vez', monthly: 'Mensual', yearly: 'Anual',
      select_amount: 'Seleccionar Monto', custom_amount: 'Monto Personalizado', enter_amount: 'Ingresar Monto',
      donor_name: 'Tu Nombre', donor_email: 'Tu Correo', donor_message: 'Mensaje (Opcional)',
      anonymous_donation: 'Hacer esta donación anónima',
      donate_with_paypal: 'Donar con PayPal', donate_with_card: 'Donar con Tarjeta',
      thank_you_donation: '¡Gracias por tu generosa donación!',
      
      // Contact Page
      contact_title: 'Contáctanos',
      contact_subtitle: 'Estamos aquí para ayudar a la comunidad de Jamaica. ¡Contáctanos en cualquier momento!',
      contact_form_title: 'Envíanos un mensaje', your_name: 'Tu Nombre', your_email: 'Tu Correo',
      subject: 'Asunto', message: 'Mensaje', send_message: 'Enviar Mensaje',
      message_sent: '¡Mensaje enviado exitosamente!', response_time: 'Respondemos en 1-2 días hábiles.',
      location: 'Ubicación', support_hours: 'Soporte 24/7',
      
      // Login/Register Page
      login_title: 'Bienvenido de Vuelta', login_subtitle: 'Inicia sesión en tu cuenta',
      register_title: 'Crear Cuenta', register_subtitle: 'Únete a la comunidad Jamaica Care',
      forgot_password: '¿Olvidaste tu Contraseña?', remember_me: 'Recuérdame',
      dont_have_account: '¿No tienes cuenta?', already_have_account: '¿Ya tienes cuenta?',
      sign_up_here: 'Regístrate aquí', sign_in_here: 'Inicia sesión aquí',
      or_continue_with: 'O continúa con', sign_in_google: 'Iniciar sesión con Google',
      account_type: 'Tipo de Cuenta', i_need_help: 'Necesito ayuda', i_want_to_volunteer: 'Quiero ser voluntario',
      agree_terms: 'Acepto los Términos de Servicio y Política de Privacidad',
      
      // Pricing Page
      pricing_title: 'Elige tu Plan', pricing_subtitle: 'Funciones premium para voluntarios dedicados',
      free_plan: 'Gratis', premium_plan: 'Premium', enterprise_plan: 'Empresarial',
      per_month: '/mes', per_year: '/año', most_popular: 'Más Popular',
      get_started: 'Comenzar', current_plan: 'Plan Actual', upgrade: 'Mejorar',
      
      // Profile Page
      profile_title: 'Configuración del Perfil', personal_info: 'Información Personal',
      account_settings: 'Configuración de Cuenta', notification_settings: 'Configuración de Notificaciones',
      change_password: 'Cambiar Contraseña', update_profile: 'Actualizar Perfil',
      upload_photo: 'Subir Foto', remove_photo: 'Eliminar Foto',
      
      // Footer
      footer_tagline: 'Empoderando comunidades a través de la conexión y el apoyo para personas con discapacidades en las 14 parroquias de Jamaica.',
      quick_links: 'Enlaces Rápidos', get_involved: 'Participar', legal: 'Legal',
      terms_of_service: 'Términos de Servicio', privacy_policy: 'Política de Privacidad', disclaimers: 'Descargos',
      all_rights_reserved: 'Todos los derechos reservados',
      
      // Misc
      dark_mode: 'Modo Oscuro', light_mode: 'Modo Claro', language: 'Idioma',
      share: 'Compartir', report: 'Reportar', verified: 'Verificado', unverified: 'No Verificado',
      online: 'En Línea', offline: 'Desconectado', new: 'Nuevo', featured: 'Destacado',
      read_more: 'Leer Más', see_all: 'Ver Todo', learn_more: 'Aprender Más',
      no_results: 'No se encontraron resultados', try_again: 'Intentar de Nuevo', error_occurred: 'Ocurrió un error',
      success: 'Éxito', error: 'Error', warning: 'Advertencia', info: 'Info',
      
      // Leaderboard
      leaderboard_title: 'Campeones de la Comunidad',
      leaderboard_subtitle: 'Celebrando a nuestros increíbles voluntarios que marcan la diferencia en Jamaica',
      top_volunteers: 'Mejores Voluntarios', parish_rankings: 'Clasificación por Parroquia',
      filter_by_parish: 'Filtrar por Parroquia', all_parishes: 'Todas las Parroquias',
      points: 'Puntos', level: 'Nivel', rank: 'Rango', requests_completed: 'Solicitudes Completadas'
    },
    
    // ==================== FRENCH ====================
    fr: {
      // Navigation
      nav_home: 'Accueil', nav_about: 'À propos', nav_volunteer: 'Bénévole', nav_contact: 'Contact',
      nav_community: 'Communauté', nav_leaderboard: 'Classement', nav_donate: 'Faire un don',
      nav_login: 'Connexion', nav_register: 'S\'inscrire', nav_profile: 'Profil', nav_logout: 'Déconnexion',
      nav_live_map: 'Carte en Direct', nav_pricing: 'Tarifs', nav_corporate: 'Entreprises',
      
      // Dashboard
      user_dashboard: 'Tableau de Bord Utilisateur', volunteer_dashboard: 'Tableau de Bord Bénévole',
      admin_dashboard: 'Tableau de Bord Admin', volunteer_offers: 'Mes Offres de Bénévolat',
      background_check: 'Vérification des Antécédents', my_requests: 'Mes Demandes', my_offers: 'Mes Offres',
      
      // Common
      welcome: 'Bienvenue à Jamaica Care', help_needed: 'Aide Nécessaire', volunteer: 'Bénévole',
      user: 'Utilisateur', create_request: 'Créer une Demande', profile: 'Profil', settings: 'Paramètres',
      logout: 'Déconnexion', login: 'Connexion', register: 'S\'inscrire', email: 'E-mail', password: 'Mot de passe',
      confirm_password: 'Confirmer le Mot de passe', name: 'Nom', full_name: 'Nom Complet', phone: 'Téléphone',
      submit: 'Soumettre', cancel: 'Annuler', save: 'Enregistrer', delete: 'Supprimer', edit: 'Modifier',
      view: 'Voir', search: 'Rechercher', filter: 'Filtrer', loading: 'Chargement...', free: 'Gratuit',
      messages: 'Messages', calendar: 'Calendrier', export: 'Exporter', back: 'Retour', next: 'Suivant',
      previous: 'Précédent', close: 'Fermer', open: 'Ouvrir', yes: 'Oui', no: 'Non', ok: 'OK',
      
      // Status
      status_pending: 'En attente', status_accepted: 'Accepté', status_completed: 'Terminé',
      status_cancelled: 'Annulé', status_rejected: 'Rejeté', status_in_progress: 'En cours',
      
      // Home Page
      hero_title: 'Autonomiser les Capacités, Créer des Possibilités',
      hero_subtitle: 'Connecter les personnes handicapées au soutien et aux opportunités qu\'elles méritent dans les 14 paroisses de la Jamaïque.',
      join_now: 'Rejoignez-nous', request_help: 'Demander de l\'Aide', become_volunteer: 'Devenir Bénévole',
      view_offers: 'Voir les Offres', people_helped: 'Personnes Aidées', active_volunteers: 'Bénévoles Actifs',
      parishes_covered: 'Paroisses Couvertes', made_in_jamaica: 'Fait en Jamaïque',
      our_services: 'Nos Services', services_subtitle: 'Soutenir les Jamaïcains avec soin, compassion et communauté',
      request_assistance: 'Demander de l\'Assistance',
      request_assistance_desc: 'Obtenez facilement le soutien dont vous avez besoin. Soumettez des demandes d\'aide et connectez-vous avec des bénévoles vérifiés.',
      volunteer_desc: 'Faites la différence en offrant votre temps et vos compétences pour aider votre communauté.',
      donate_desc: 'Soutenez notre mission et aidez-nous à étendre nos services dans toute la Jamaïque.',
      offers_opportunities: 'Offres et Opportunités',
      offers_opportunities_desc: 'Découvrez des offres, ressources et programmes adaptés à vos besoins.',
      island_wide_coverage: 'Couverture sur Toute l\'Île',
      support_personal: 'Un soutien personnalisé',
      support_personal_desc: 'Jamaica Care connecte les voisins avec la localisation en temps réel, des demandes guidées et une communication claire.',
      feature_1: 'Profils de bénévoles vérifiés et réponses rapides',
      feature_2: 'Demandes géolocalisées pour une aide rapide',
      feature_3: 'Suivi clair de l\'état de chaque demande',
      feature_4: 'Couverture dans les 14 paroisses',
      explore_requests: 'Explorer les Demandes',
      watch_learn: 'Regarder et Apprendre', disability_awareness: 'Sensibilisation au Handicap en Jamaïque',
      disability_awareness_desc: 'Apprenez sur les droits des personnes handicapées et le soutien communautaire',
      support_mission: 'Soutenez Notre Mission',
      support_mission_desc: 'Votre don aide à atteindre plus de Jamaïcains dans le besoin.',
      join_community: 'Rejoignez la communauté Jamaica Care aujourd\'hui',
      join_community_desc: 'Ensemble, nous pouvons construire une Jamaïque plus inclusive.',
      join_community_btn: 'Rejoindre la Communauté', go_premium: 'Passer Premium',
      
      // About, Volunteer, Donate, Contact, Login, Pricing, Profile, Footer, Misc
      about_title: 'À Propos de Jamaica Care', about_subtitle: 'Notre mission est de connecter les personnes handicapées au soutien.',
      our_mission: 'Notre Mission', our_vision: 'Notre Vision', our_values: 'Nos Valeurs',
      mission_text: 'Autonomiser les Jamaïcains handicapés en les connectant avec des bénévoles et des services essentiels.',
      vision_text: 'Une Jamaïque où chaque personne handicapée a un accès égal aux opportunités.',
      our_team: 'Notre Équipe', our_story: 'Notre Histoire', contact_us: 'Contactez-nous',
      volunteer_title: 'Devenez Bénévole', volunteer_subtitle: 'Pas de frais. Pas d\'abonnement. Juste vous faisant la différence.',
      signup_free: 'Inscription Gratuite', how_it_works: 'Comment ça Marche',
      step_1_title: 'Inscrivez-vous', step_1_desc: 'Créez votre compte bénévole gratuit en minutes.',
      step_2_title: 'Vérification', step_2_desc: 'Complétez un processus de vérification simple.',
      step_3_title: 'Commencez à Aider', step_3_desc: 'Parcourez les demandes et offrez votre aide.',
      why_volunteer: 'Pourquoi être Bénévole?', volunteer_benefits: 'Avantages du Bénévolat',
      benefit_1: 'Faites une vraie différence dans votre communauté',
      benefit_2: 'Horaires flexibles', benefit_3: 'Gagnez des badges', benefit_4: 'Connectez-vous avec des gens',
      donate_title: 'Soutenez Notre Mission', donate_subtitle: 'Votre don aide à connecter plus de Jamaïcains.',
      donate_now: 'Faire un Don', monthly_giving: 'Don Mensuel', sponsor_parish: 'Parrainer une Paroisse',
      one_time: 'Une Fois', monthly: 'Mensuel', yearly: 'Annuel',
      select_amount: 'Sélectionner le Montant', custom_amount: 'Montant Personnalisé', enter_amount: 'Entrer le Montant',
      donor_name: 'Votre Nom', donor_email: 'Votre E-mail', donor_message: 'Message (Optionnel)',
      anonymous_donation: 'Faire un don anonyme', donate_with_paypal: 'Donner avec PayPal', donate_with_card: 'Donner par Carte',
      thank_you_donation: 'Merci pour votre généreuse donation!',
      contact_title: 'Contactez-nous', contact_subtitle: 'Nous sommes là pour aider. Contactez-nous!',
      contact_form_title: 'Envoyez-nous un message', your_name: 'Votre Nom', your_email: 'Votre E-mail',
      subject: 'Sujet', message: 'Message', send_message: 'Envoyer le Message',
      message_sent: 'Message envoyé avec succès!', response_time: 'Nous répondons sous 1-2 jours ouvrables.',
      location: 'Emplacement', support_hours: 'Support 24/7',
      login_title: 'Bon Retour', login_subtitle: 'Connectez-vous à votre compte',
      register_title: 'Créer un Compte', register_subtitle: 'Rejoignez la communauté Jamaica Care',
      forgot_password: 'Mot de passe oublié?', remember_me: 'Se souvenir de moi',
      dont_have_account: 'Pas de compte?', already_have_account: 'Déjà un compte?',
      sign_up_here: 'Inscrivez-vous ici', sign_in_here: 'Connectez-vous ici',
      or_continue_with: 'Ou continuer avec', sign_in_google: 'Se connecter avec Google',
      account_type: 'Type de Compte', i_need_help: 'J\'ai besoin d\'aide', i_want_to_volunteer: 'Je veux être bénévole',
      agree_terms: 'J\'accepte les Conditions de Service et la Politique de Confidentialité',
      pricing_title: 'Choisissez Votre Plan', pricing_subtitle: 'Fonctionnalités premium pour bénévoles dédiés',
      free_plan: 'Gratuit', premium_plan: 'Premium', enterprise_plan: 'Entreprise',
      per_month: '/mois', per_year: '/an', most_popular: 'Plus Populaire',
      get_started: 'Commencer', current_plan: 'Plan Actuel', upgrade: 'Améliorer',
      profile_title: 'Paramètres du Profil', personal_info: 'Informations Personnelles',
      account_settings: 'Paramètres du Compte', notification_settings: 'Paramètres de Notification',
      change_password: 'Changer le Mot de passe', update_profile: 'Mettre à jour le Profil',
      upload_photo: 'Télécharger une Photo', remove_photo: 'Supprimer la Photo',
      footer_tagline: 'Autonomiser les communautés à travers la connexion et le soutien.',
      quick_links: 'Liens Rapides', get_involved: 'S\'impliquer', legal: 'Mentions Légales',
      terms_of_service: 'Conditions de Service', privacy_policy: 'Politique de Confidentialité', disclaimers: 'Avertissements',
      all_rights_reserved: 'Tous droits réservés',
      dark_mode: 'Mode Sombre', light_mode: 'Mode Clair', language: 'Langue',
      share: 'Partager', report: 'Signaler', verified: 'Vérifié', unverified: 'Non Vérifié',
      online: 'En Ligne', offline: 'Hors Ligne', new: 'Nouveau', featured: 'En Vedette',
      read_more: 'Lire Plus', see_all: 'Voir Tout', learn_more: 'En Savoir Plus',
      no_results: 'Aucun résultat trouvé', try_again: 'Réessayer', error_occurred: 'Une erreur s\'est produite',
      success: 'Succès', error: 'Erreur', warning: 'Avertissement', info: 'Info',
      
      // Leaderboard
      leaderboard_title: 'Champions de la Communauté',
      leaderboard_subtitle: 'Célébrons nos incroyables bénévoles qui font la différence en Jamaïque',
      top_volunteers: 'Meilleurs Bénévoles', parish_rankings: 'Classement par Paroisse',
      filter_by_parish: 'Filtrer par Paroisse', all_parishes: 'Toutes les Paroisses',
      points: 'Points', level: 'Niveau', rank: 'Rang', requests_completed: 'Demandes Complétées'
    },
    
    // ==================== GERMAN ====================
    de: {
      nav_home: 'Startseite', nav_about: 'Über uns', nav_volunteer: 'Freiwillig', nav_contact: 'Kontakt',
      nav_community: 'Gemeinschaft', nav_leaderboard: 'Rangliste', nav_donate: 'Spenden',
      nav_login: 'Anmelden', nav_register: 'Registrieren', nav_profile: 'Profil', nav_logout: 'Abmelden',
      nav_live_map: 'Live-Karte', nav_pricing: 'Preise', nav_corporate: 'Unternehmen',
      user_dashboard: 'Benutzer-Dashboard', volunteer_dashboard: 'Freiwilligen-Dashboard',
      admin_dashboard: 'Admin-Dashboard', volunteer_offers: 'Meine Freiwilligenangebote',
      background_check: 'Hintergrundprüfung', my_requests: 'Meine Anfragen', my_offers: 'Meine Angebote',
      welcome: 'Willkommen bei Jamaica Care', help_needed: 'Hilfe Benötigt', volunteer: 'Freiwilliger',
      user: 'Benutzer', create_request: 'Anfrage Erstellen', profile: 'Profil', settings: 'Einstellungen',
      logout: 'Abmelden', login: 'Anmelden', register: 'Registrieren', email: 'E-Mail', password: 'Passwort',
      confirm_password: 'Passwort Bestätigen', name: 'Name', full_name: 'Vollständiger Name', phone: 'Telefon',
      submit: 'Absenden', cancel: 'Abbrechen', save: 'Speichern', delete: 'Löschen', edit: 'Bearbeiten',
      view: 'Ansehen', search: 'Suchen', filter: 'Filtern', loading: 'Laden...', free: 'Kostenlos',
      messages: 'Nachrichten', calendar: 'Kalender', export: 'Exportieren', back: 'Zurück', next: 'Weiter',
      previous: 'Vorherige', close: 'Schließen', open: 'Öffnen', yes: 'Ja', no: 'Nein', ok: 'OK',
      status_pending: 'Ausstehend', status_accepted: 'Akzeptiert', status_completed: 'Abgeschlossen',
      status_cancelled: 'Abgebrochen', status_rejected: 'Abgelehnt', status_in_progress: 'In Bearbeitung',
      hero_title: 'Fähigkeiten Stärken, Möglichkeiten Schaffen',
      hero_subtitle: 'Menschen mit Behinderungen mit Unterstützung und Möglichkeiten in allen 14 Gemeinden Jamaikas verbinden.',
      join_now: 'Jetzt Beitreten', request_help: 'Hilfe Anfordern', become_volunteer: 'Freiwilliger Werden',
      view_offers: 'Angebote Ansehen', people_helped: 'Menschen Geholfen', active_volunteers: 'Aktive Freiwillige',
      parishes_covered: 'Abgedeckte Gemeinden', made_in_jamaica: 'Made in Jamaika',
      our_services: 'Unsere Dienste', services_subtitle: 'Jamaikaner mit Fürsorge und Gemeinschaft unterstützen',
      request_assistance: 'Hilfe Anfordern',
      request_assistance_desc: 'Erhalten Sie einfach die Unterstützung, die Sie benötigen.',
      volunteer_desc: 'Machen Sie einen Unterschied, indem Sie Ihre Zeit und Fähigkeiten anbieten.',
      donate_desc: 'Unterstützen Sie unsere Mission und helfen Sie uns, unsere Dienste zu erweitern.',
      offers_opportunities: 'Angebote und Möglichkeiten',
      offers_opportunities_desc: 'Entdecken Sie Angebote und Programme für Ihre Bedürfnisse.',
      island_wide_coverage: 'Inselweite Abdeckung', support_personal: 'Persönliche Unterstützung',
      support_personal_desc: 'Jamaica Care verbindet Nachbarn mit Echtzeit-Standort und klarer Kommunikation.',
      feature_1: 'Verifizierte Freiwilligenprofile', feature_2: 'Standortbezogene Anfragen',
      feature_3: 'Klare Statusverfolgung', feature_4: 'Abdeckung in allen 14 Gemeinden',
      explore_requests: 'Anfragen Erkunden', watch_learn: 'Schauen und Lernen',
      disability_awareness: 'Behinderungsbewusstsein in Jamaika',
      disability_awareness_desc: 'Erfahren Sie mehr über Behindertenrechte und Gemeinschaftsunterstützung',
      support_mission: 'Unterstützen Sie Unsere Mission',
      support_mission_desc: 'Ihre Spende hilft, mehr Jamaikaner zu erreichen.',
      join_community: 'Treten Sie der Jamaica Care Gemeinschaft bei',
      join_community_desc: 'Gemeinsam können wir ein inklusiveres Jamaika aufbauen.',
      join_community_btn: 'Der Gemeinschaft Beitreten', go_premium: 'Premium Werden',
      about_title: 'Über Jamaica Care', about_subtitle: 'Unsere Mission ist es, Menschen mit Behinderungen zu verbinden.',
      our_mission: 'Unsere Mission', our_vision: 'Unsere Vision', our_values: 'Unsere Werte',
      mission_text: 'Jamaikanische Menschen mit Behinderungen durch Verbindung mit Freiwilligen stärken.',
      vision_text: 'Ein Jamaika, in dem jede Person mit Behinderung gleichen Zugang hat.',
      our_team: 'Unser Team', our_story: 'Unsere Geschichte', contact_us: 'Kontaktieren Sie uns',
      volunteer_title: 'Freiwilliger Werden', volunteer_subtitle: 'Keine Gebühren. Machen Sie den Unterschied.',
      signup_free: 'Kostenlos Registrieren', how_it_works: 'So Funktioniert es',
      step_1_title: 'Registrieren', step_1_desc: 'Erstellen Sie Ihr kostenloses Konto.',
      step_2_title: 'Verifizieren', step_2_desc: 'Vervollständigen Sie die Verifizierung.',
      step_3_title: 'Helfen', step_3_desc: 'Durchsuchen Sie Anfragen und bieten Sie Hilfe an.',
      why_volunteer: 'Warum Freiwilliger sein?', volunteer_benefits: 'Vorteile des Ehrenamts',
      benefit_1: 'Machen Sie einen echten Unterschied', benefit_2: 'Flexible Zeitplanung',
      benefit_3: 'Verdienen Sie Abzeichen', benefit_4: 'Verbinden Sie sich mit Gleichgesinnten',
      donate_title: 'Unterstützen Sie Unsere Mission', donate_subtitle: 'Ihre Spende hilft mehr Jamaikanern.',
      donate_now: 'Jetzt Spenden', monthly_giving: 'Monatliche Spende', sponsor_parish: 'Gemeinde Sponsern',
      one_time: 'Einmalig', monthly: 'Monatlich', yearly: 'Jährlich',
      select_amount: 'Betrag Auswählen', custom_amount: 'Eigener Betrag', enter_amount: 'Betrag Eingeben',
      donor_name: 'Ihr Name', donor_email: 'Ihre E-Mail', donor_message: 'Nachricht (Optional)',
      anonymous_donation: 'Anonym spenden', donate_with_paypal: 'Mit PayPal Spenden', donate_with_card: 'Mit Karte Spenden',
      thank_you_donation: 'Vielen Dank für Ihre großzügige Spende!',
      contact_title: 'Kontaktieren Sie Uns', contact_subtitle: 'Wir sind hier, um zu helfen.',
      contact_form_title: 'Nachricht Senden', your_name: 'Ihr Name', your_email: 'Ihre E-Mail',
      subject: 'Betreff', message: 'Nachricht', send_message: 'Nachricht Senden',
      message_sent: 'Nachricht erfolgreich gesendet!', response_time: 'Wir antworten innerhalb von 1-2 Werktagen.',
      location: 'Standort', support_hours: '24/7 Support',
      login_title: 'Willkommen Zurück', login_subtitle: 'Melden Sie sich bei Ihrem Konto an',
      register_title: 'Konto Erstellen', register_subtitle: 'Treten Sie der Jamaica Care Gemeinschaft bei',
      forgot_password: 'Passwort Vergessen?', remember_me: 'Angemeldet bleiben',
      dont_have_account: 'Kein Konto?', already_have_account: 'Bereits ein Konto?',
      sign_up_here: 'Hier Registrieren', sign_in_here: 'Hier Anmelden',
      or_continue_with: 'Oder fortfahren mit', sign_in_google: 'Mit Google Anmelden',
      account_type: 'Kontotyp', i_need_help: 'Ich brauche Hilfe', i_want_to_volunteer: 'Ich möchte helfen',
      agree_terms: 'Ich akzeptiere die Nutzungsbedingungen und Datenschutzrichtlinie',
      pricing_title: 'Wählen Sie Ihren Plan', pricing_subtitle: 'Premium-Funktionen für engagierte Freiwillige',
      free_plan: 'Kostenlos', premium_plan: 'Premium', enterprise_plan: 'Unternehmen',
      per_month: '/Monat', per_year: '/Jahr', most_popular: 'Am Beliebtesten',
      get_started: 'Loslegen', current_plan: 'Aktueller Plan', upgrade: 'Upgraden',
      profile_title: 'Profileinstellungen', personal_info: 'Persönliche Informationen',
      account_settings: 'Kontoeinstellungen', notification_settings: 'Benachrichtigungseinstellungen',
      change_password: 'Passwort Ändern', update_profile: 'Profil Aktualisieren',
      upload_photo: 'Foto Hochladen', remove_photo: 'Foto Entfernen',
      footer_tagline: 'Gemeinschaften durch Verbindung und Unterstützung stärken.',
      quick_links: 'Schnelllinks', get_involved: 'Mitmachen', legal: 'Rechtliches',
      terms_of_service: 'Nutzungsbedingungen', privacy_policy: 'Datenschutzrichtlinie', disclaimers: 'Haftungsausschlüsse',
      all_rights_reserved: 'Alle Rechte vorbehalten',
      dark_mode: 'Dunkelmodus', light_mode: 'Hellmodus', language: 'Sprache',
      share: 'Teilen', report: 'Melden', verified: 'Verifiziert', unverified: 'Nicht Verifiziert',
      online: 'Online', offline: 'Offline', new: 'Neu', featured: 'Empfohlen',
      read_more: 'Mehr Lesen', see_all: 'Alle Anzeigen', learn_more: 'Mehr Erfahren',
      no_results: 'Keine Ergebnisse gefunden', try_again: 'Erneut Versuchen', error_occurred: 'Ein Fehler ist aufgetreten',
      success: 'Erfolg', error: 'Fehler', warning: 'Warnung', info: 'Info',
      
      // Leaderboard
      leaderboard_title: 'Gemeinschafts-Champions',
      leaderboard_subtitle: 'Wir feiern unsere großartigen Freiwilligen, die in Jamaika einen Unterschied machen',
      top_volunteers: 'Top Freiwillige', parish_rankings: 'Gemeinde-Rangliste',
      filter_by_parish: 'Nach Gemeinde Filtern', all_parishes: 'Alle Gemeinden',
      points: 'Punkte', level: 'Level', rank: 'Rang', requests_completed: 'Anfragen Abgeschlossen'
    },
    
    // ==================== JAMAICAN PATOIS ====================
    jm: {
      nav_home: 'Home', nav_about: 'Bout Wi', nav_volunteer: 'Helpa', nav_contact: 'Link Wi',
      nav_community: 'Community', nav_leaderboard: 'Top Helpas', nav_donate: 'Gi Support',
      nav_login: 'Log Een', nav_register: 'Sign Up', nav_profile: 'Profile', nav_logout: 'Log Out',
      nav_live_map: 'Live Map', nav_pricing: 'Prices', nav_corporate: 'Business',
      user_dashboard: 'Yooza Dashboard', volunteer_dashboard: 'Helpa Dashboard',
      admin_dashboard: 'Admin Dashboard', volunteer_offers: 'Mi Helpa Offers',
      background_check: 'Background Check', my_requests: 'Mi Requests', my_offers: 'Mi Offers',
      welcome: 'Weh Gwaan! Welcome to Jamaica Care', help_needed: 'Help Need', volunteer: 'Helpa',
      user: 'Yooza', create_request: 'Mek Request', profile: 'Profile', settings: 'Settings',
      logout: 'Log Out', login: 'Log Een', register: 'Sign Up', email: 'Email', password: 'Password',
      confirm_password: 'Confirm Password', name: 'Name', full_name: 'Full Name', phone: 'Phone',
      submit: 'Sen Eet', cancel: 'Cancel', save: 'Save', delete: 'Dash Weh', edit: 'Change Eet',
      view: 'Look Pon', search: 'Search', filter: 'Filter', loading: 'Loading...', free: 'Free',
      messages: 'Messages', calendar: 'Calendar', export: 'Export', back: 'Go Back', next: 'Next',
      previous: 'Before', close: 'Close', open: 'Open', yes: 'Yeah', no: 'Nah', ok: 'Alright',
      status_pending: 'Waiting', status_accepted: 'Tek', status_completed: 'Done',
      status_cancelled: 'Cancel', status_rejected: 'Nah Go Work', status_in_progress: 'A Work Pon It',
      hero_title: 'Mek Everybody Strong, Mek Tings Possible',
      hero_subtitle: 'Wi a connect people wid disability to di help dem deserve cross all 14 parish a Jamaica.',
      join_now: 'Join Wi Now', request_help: 'Ask Fi Help', become_volunteer: 'Become A Helpa',
      view_offers: 'Look Pon Offers', people_helped: 'People Wi Help', active_volunteers: 'Active Helpas',
      parishes_covered: 'Parish Wi Cover', made_in_jamaica: 'Made Inna Jamaica',
      our_services: 'Wi Core Services', services_subtitle: 'Supportin Jamaicans wid care, compassion, an community',
      request_assistance: 'Ask Fi Help',
      request_assistance_desc: 'Get di support yuh need easy. Submit help request an get connected wid verified helpas.',
      volunteer_desc: 'Mek a difference by offerin yuh time an skills fi help people inna yuh community.',
      donate_desc: 'Support wi mission an help wi expand services to all a Jamaica.',
      offers_opportunities: 'Offers an Opportunity',
      offers_opportunities_desc: 'Discover offers, resources, an programs fi yuh needs.',
      island_wide_coverage: 'All Cross Di Island', support_personal: 'Support dat feel personal',
      support_personal_desc: 'Jamaica Care bring neighbas togeda wid real-time location an clear communication - from Kingston to Mobay.',
      feature_1: 'Verified helpa profiles an fast response', feature_2: 'Location-aware request fi timely help',
      feature_3: 'Clear status tracking fi each request', feature_4: 'Coverage cross all 14 parish',
      explore_requests: 'Explore Requests', watch_learn: 'Watch an Learn',
      disability_awareness: 'Disability Awareness inna Jamaica',
      disability_awareness_desc: 'Learn bout disability rights, inclusion, an community support inna Jamaica',
      support_mission: 'Support Di Mission',
      support_mission_desc: 'Yuh donation help wi reach more Jamaicans who need help. Every contribution mek a difference.',
      join_community: 'Join di Jamaica Care community today',
      join_community_desc: 'Togeda wi can build a more inclusive an supportive Jamaica.',
      join_community_btn: 'Join Di Community', go_premium: 'Go Premium',
      about_title: 'Bout Jamaica Care', about_subtitle: 'Wi mission is fi connect people wid disability to support.',
      our_mission: 'Wi Mission', our_vision: 'Wi Vision', our_values: 'Wi Values',
      mission_text: 'Fi empower Jamaicans wid disability by connectin dem wid compassionate helpas an essential services.',
      vision_text: 'A Jamaica weh every person wid disability have equal access to opportunity an support.',
      our_team: 'Wi Team', our_story: 'Wi Story', contact_us: 'Link Wi',
      volunteer_title: 'Become A Helpa', volunteer_subtitle: 'No money. No subscription. Just yuh mekkin a difference.',
      signup_free: 'Sign Up Free', how_it_works: 'How It Work',
      step_1_title: 'Sign Up', step_1_desc: 'Create yuh free helpa account quick.',
      step_2_title: 'Get Verified', step_2_desc: 'Complete a simple verification process.',
      step_3_title: 'Start Helpin', step_3_desc: 'Browse requests an offer yuh assistance.',
      why_volunteer: 'Why Be A Helpa?', volunteer_benefits: 'Helpa Benefits',
      benefit_1: 'Mek a real difference inna yuh community', benefit_2: 'Flexible time - help when yuh can',
      benefit_3: 'Earn badges an recognition', benefit_4: 'Connect wid like-minded people',
      donate_title: 'Support Di Mission', donate_subtitle: 'Yuh donation help wi connect more Jamaicans to support.',
      donate_now: 'Donate Now', monthly_giving: 'Monthly Giving', sponsor_parish: 'Sponsor A Parish',
      one_time: 'One Time', monthly: 'Monthly', yearly: 'Yearly',
      select_amount: 'Select Amount', custom_amount: 'Custom Amount', enter_amount: 'Enter Amount',
      donor_name: 'Yuh Name', donor_email: 'Yuh Email', donor_message: 'Message (Optional)',
      anonymous_donation: 'Mek dis donation anonymous', donate_with_paypal: 'Donate wid PayPal', donate_with_card: 'Donate wid Card',
      thank_you_donation: 'Respect fi yuh generous donation!',
      contact_title: 'Link Wi', contact_subtitle: 'Wi deh yah fi help Jamaica community. Reach out anytime!',
      contact_form_title: 'Sen wi a message', your_name: 'Yuh Name', your_email: 'Yuh Email',
      subject: 'Subject', message: 'Message', send_message: 'Sen Message',
      message_sent: 'Message sen good!', response_time: 'Wi respond inna 1-2 business days.',
      location: 'Location', support_hours: '24/7 Support',
      login_title: 'Welcome Back', login_subtitle: 'Log een to yuh account',
      register_title: 'Create Account', register_subtitle: 'Join di Jamaica Care family',
      forgot_password: 'Forget Yuh Password?', remember_me: 'Remember Mi',
      dont_have_account: 'No account yet?', already_have_account: 'Already have account?',
      sign_up_here: 'Sign up yah', sign_in_here: 'Log een yah',
      or_continue_with: 'Or continue wid', sign_in_google: 'Log een wid Google',
      account_type: 'Account Type', i_need_help: 'Mi need help', i_want_to_volunteer: 'Mi waan help people',
      agree_terms: 'Mi agree to di Terms an Privacy Policy',
      pricing_title: 'Choose Yuh Plan', pricing_subtitle: 'Premium features fi dedicated helpas',
      free_plan: 'Free', premium_plan: 'Premium', enterprise_plan: 'Enterprise',
      per_month: '/month', per_year: '/year', most_popular: 'Most Popular',
      get_started: 'Get Started', current_plan: 'Current Plan', upgrade: 'Upgrade',
      profile_title: 'Profile Settings', personal_info: 'Personal Info',
      account_settings: 'Account Settings', notification_settings: 'Notification Settings',
      change_password: 'Change Password', update_profile: 'Update Profile',
      upload_photo: 'Upload Photo', remove_photo: 'Remove Photo',
      footer_tagline: 'Empowerin communities through connection an support fi people wid disabilities cross Jamaica 14 parishes.',
      quick_links: 'Quick Links', get_involved: 'Get Involved', legal: 'Legal',
      terms_of_service: 'Terms a Service', privacy_policy: 'Privacy Policy', disclaimers: 'Disclaimers',
      all_rights_reserved: 'All rights reserved',
      dark_mode: 'Dark Mode', light_mode: 'Light Mode', language: 'Language',
      share: 'Share', report: 'Report', verified: 'Verified', unverified: 'Not Verified',
      online: 'Online', offline: 'Offline', new: 'New', featured: 'Featured',
      read_more: 'Read More', see_all: 'See All', learn_more: 'Learn More',
      no_results: 'Nutten find', try_again: 'Try Again', error_occurred: 'Someting go wrong',
      success: 'Nice!', error: 'Error', warning: 'Warning', info: 'Info',
      
      // Leaderboard
      leaderboard_title: 'Community Champs',
      leaderboard_subtitle: 'Big up di amazing helpas dem weh a mek tings betta inna Jamaica',
      top_volunteers: 'Top Helpas', parish_rankings: 'Parish Rankings',
      filter_by_parish: 'Filter by Parish', all_parishes: 'All Parishes',
      points: 'Points', level: 'Level', rank: 'Rank', requests_completed: 'Tings Done'
    },
    
    // ==================== CHINESE ====================
    zh: {
      nav_home: '首页', nav_about: '关于我们', nav_volunteer: '志愿者', nav_contact: '联系我们',
      nav_community: '社区', nav_leaderboard: '排行榜', nav_donate: '捐赠',
      nav_login: '登录', nav_register: '注册', nav_profile: '个人资料', nav_logout: '退出',
      nav_live_map: '实时地图', nav_pricing: '价格', nav_corporate: '企业',
      user_dashboard: '用户仪表板', volunteer_dashboard: '志愿者仪表板',
      admin_dashboard: '管理员仪表板', volunteer_offers: '我的志愿服务',
      background_check: '背景调查', my_requests: '我的请求', my_offers: '我的服务',
      welcome: '欢迎来到牙买加关怀', help_needed: '需要帮助', volunteer: '志愿者',
      user: '用户', create_request: '创建请求', profile: '个人资料', settings: '设置',
      logout: '退出', login: '登录', register: '注册', email: '电子邮件', password: '密码',
      confirm_password: '确认密码', name: '姓名', full_name: '全名', phone: '电话',
      submit: '提交', cancel: '取消', save: '保存', delete: '删除', edit: '编辑',
      view: '查看', search: '搜索', filter: '筛选', loading: '加载中...', free: '免费',
      messages: '消息', calendar: '日历', export: '导出', back: '返回', next: '下一步',
      previous: '上一步', close: '关闭', open: '打开', yes: '是', no: '否', ok: '好的',
      status_pending: '待处理', status_accepted: '已接受', status_completed: '已完成',
      status_cancelled: '已取消', status_rejected: '已拒绝', status_in_progress: '进行中',
      hero_title: '赋能能力，创造可能',
      hero_subtitle: '连接牙买加14个教区的残疾人士与他们应得的支持和机会。',
      join_now: '立即加入', request_help: '请求帮助', become_volunteer: '成为志愿者',
      view_offers: '查看服务', people_helped: '已帮助人数', active_volunteers: '活跃志愿者',
      parishes_covered: '覆盖教区', made_in_jamaica: '牙买加制造',
      our_services: '我们的核心服务', services_subtitle: '以关怀、同情和社区精神支持牙买加人',
      request_assistance: '请求帮助', request_assistance_desc: '轻松获得所需支持。提交帮助请求并与经过验证的志愿者联系。',
      volunteer_desc: '通过提供您的时间和技能来帮助社区，创造改变。',
      donate_desc: '支持我们的使命，帮助我们将服务扩展到牙买加各地。',
      offers_opportunities: '服务与机会', offers_opportunities_desc: '发现适合您需求的各种服务、资源和项目。',
      island_wide_coverage: '全岛覆盖', support_personal: '个性化支持',
      support_personal_desc: '牙买加关怀通过实时定位、引导请求和清晰沟通将邻居连接在一起。',
      feature_1: '经过验证的志愿者档案和快速响应', feature_2: '基于位置的及时帮助请求',
      feature_3: '清晰的状态跟踪', feature_4: '覆盖全部14个教区',
      explore_requests: '探索请求', watch_learn: '观看与学习',
      disability_awareness: '牙买加残疾意识', disability_awareness_desc: '了解牙买加的残疾权利、包容和社区支持',
      support_mission: '支持我们的使命', support_mission_desc: '您的捐赠帮助我们接触更多需要帮助的牙买加人。',
      join_community: '今天就加入牙买加关怀社区', join_community_desc: '携手共建更包容、更有爱的牙买加。',
      join_community_btn: '加入社区', go_premium: '升级高级版',
      about_title: '关于牙买加关怀', about_subtitle: '我们的使命是连接残疾人士与所需支持。',
      our_mission: '我们的使命', our_vision: '我们的愿景', our_values: '我们的价值观',
      mission_text: '通过连接有同情心的志愿者和基本服务，赋能牙买加残疾人士。',
      vision_text: '一个每个残疾人都能平等获得机会和支持的牙买加。',
      our_team: '我们的团队', our_story: '我们的故事', contact_us: '联系我们',
      volunteer_title: '成为志愿者', volunteer_subtitle: '无费用、无订阅，只需您做出改变。',
      signup_free: '免费注册', how_it_works: '如何运作',
      step_1_title: '注册', step_1_desc: '几分钟内创建免费志愿者账户。',
      step_2_title: '验证', step_2_desc: '完成简单的验证流程。',
      step_3_title: '开始帮助', step_3_desc: '浏览请求并提供帮助。',
      why_volunteer: '为什么做志愿者？', volunteer_benefits: '志愿者福利',
      benefit_1: '在社区中创造真正的改变', benefit_2: '灵活安排时间',
      benefit_3: '获得徽章和认可', benefit_4: '与志同道合的人联系',
      donate_title: '支持我们的使命', donate_subtitle: '您的捐赠帮助更多牙买加人获得支持服务。',
      donate_now: '立即捐赠', monthly_giving: '每月捐赠', sponsor_parish: '赞助教区',
      one_time: '一次性', monthly: '每月', yearly: '每年',
      select_amount: '选择金额', custom_amount: '自定义金额', enter_amount: '输入金额',
      donor_name: '您的姓名', donor_email: '您的邮箱', donor_message: '留言（可选）',
      anonymous_donation: '匿名捐赠', donate_with_paypal: '使用PayPal捐赠', donate_with_card: '使用银行卡捐赠',
      thank_you_donation: '感谢您的慷慨捐赠！',
      contact_title: '联系我们', contact_subtitle: '我们随时为牙买加社区提供帮助。',
      contact_form_title: '给我们留言', your_name: '您的姓名', your_email: '您的邮箱',
      subject: '主题', message: '消息', send_message: '发送消息',
      message_sent: '消息发送成功！', response_time: '我们将在1-2个工作日内回复。',
      location: '地点', support_hours: '24/7全天候支持',
      login_title: '欢迎回来', login_subtitle: '登录您的账户',
      register_title: '创建账户', register_subtitle: '加入牙买加关怀社区',
      forgot_password: '忘记密码？', remember_me: '记住我',
      dont_have_account: '没有账户？', already_have_account: '已有账户？',
      sign_up_here: '在此注册', sign_in_here: '在此登录',
      or_continue_with: '或继续使用', sign_in_google: '使用Google登录',
      account_type: '账户类型', i_need_help: '我需要帮助', i_want_to_volunteer: '我想做志愿者',
      agree_terms: '我同意服务条款和隐私政策',
      pricing_title: '选择您的计划', pricing_subtitle: '为专注志愿者提供高级功能',
      free_plan: '免费', premium_plan: '高级版', enterprise_plan: '企业版',
      per_month: '/月', per_year: '/年', most_popular: '最受欢迎',
      get_started: '开始使用', current_plan: '当前计划', upgrade: '升级',
      profile_title: '个人资料设置', personal_info: '个人信息',
      account_settings: '账户设置', notification_settings: '通知设置',
      change_password: '更改密码', update_profile: '更新资料',
      upload_photo: '上传照片', remove_photo: '删除照片',
      footer_tagline: '通过连接和支持，赋能牙买加14个教区的残疾人社区。',
      quick_links: '快速链接', get_involved: '参与其中', legal: '法律信息',
      terms_of_service: '服务条款', privacy_policy: '隐私政策', disclaimers: '免责声明',
      all_rights_reserved: '版权所有',
      dark_mode: '深色模式', light_mode: '浅色模式', language: '语言',
      share: '分享', report: '举报', verified: '已验证', unverified: '未验证',
      online: '在线', offline: '离线', new: '新', featured: '精选',
      read_more: '阅读更多', see_all: '查看全部', learn_more: '了解更多',
      no_results: '未找到结果', try_again: '重试', error_occurred: '发生错误',
      success: '成功', error: '错误', warning: '警告', info: '信息',
      
      // Leaderboard
      leaderboard_title: '社区冠军',
      leaderboard_subtitle: '庆祝我们在牙买加做出贡献的优秀志愿者',
      top_volunteers: '顶级志愿者', parish_rankings: '教区排名',
      filter_by_parish: '按教区筛选', all_parishes: '所有教区',
      points: '积分', level: '等级', rank: '排名', requests_completed: '完成的请求'
    },
    
    // ==================== PORTUGUESE ====================
    pt: {
      nav_home: 'Início', nav_about: 'Sobre', nav_volunteer: 'Voluntário', nav_contact: 'Contato',
      nav_community: 'Comunidade', nav_leaderboard: 'Classificação', nav_donate: 'Doar',
      nav_login: 'Entrar', nav_register: 'Cadastrar', nav_profile: 'Perfil', nav_logout: 'Sair',
      nav_live_map: 'Mapa ao Vivo', nav_pricing: 'Preços', nav_corporate: 'Empresas',
      user_dashboard: 'Painel do Usuário', volunteer_dashboard: 'Painel do Voluntário',
      admin_dashboard: 'Painel Admin', volunteer_offers: 'Minhas Ofertas de Voluntariado',
      background_check: 'Verificação de Antecedentes', my_requests: 'Meus Pedidos', my_offers: 'Minhas Ofertas',
      welcome: 'Bem-vindo ao Jamaica Care', help_needed: 'Ajuda Necessária', volunteer: 'Voluntário',
      user: 'Usuário', create_request: 'Criar Pedido', profile: 'Perfil', settings: 'Configurações',
      logout: 'Sair', login: 'Entrar', register: 'Cadastrar', email: 'E-mail', password: 'Senha',
      confirm_password: 'Confirmar Senha', name: 'Nome', full_name: 'Nome Completo', phone: 'Telefone',
      submit: 'Enviar', cancel: 'Cancelar', save: 'Salvar', delete: 'Excluir', edit: 'Editar',
      view: 'Ver', search: 'Buscar', filter: 'Filtrar', loading: 'Carregando...', free: 'Grátis',
      messages: 'Mensagens', calendar: 'Calendário', export: 'Exportar', back: 'Voltar', next: 'Próximo',
      previous: 'Anterior', close: 'Fechar', open: 'Abrir', yes: 'Sim', no: 'Não', ok: 'OK',
      status_pending: 'Pendente', status_accepted: 'Aceito', status_completed: 'Concluído',
      status_cancelled: 'Cancelado', status_rejected: 'Rejeitado', status_in_progress: 'Em Andamento',
      hero_title: 'Capacitando Habilidades, Criando Possibilidades',
      hero_subtitle: 'Conectando pessoas com deficiência ao apoio e oportunidades que merecem nas 14 paróquias da Jamaica.',
      join_now: 'Junte-se Agora', request_help: 'Solicitar Ajuda', become_volunteer: 'Seja Voluntário',
      view_offers: 'Ver Ofertas', people_helped: 'Pessoas Ajudadas', active_volunteers: 'Voluntários Ativos',
      parishes_covered: 'Paróquias Cobertas', made_in_jamaica: 'Feito na Jamaica',
      our_services: 'Nossos Serviços', services_subtitle: 'Apoiando jamaicanos com cuidado, compaixão e comunidade',
      request_assistance: 'Solicitar Assistência',
      request_assistance_desc: 'Obtenha o apoio que você precisa facilmente. Envie pedidos de ajuda e conecte-se com voluntários verificados.',
      volunteer_desc: 'Faça a diferença oferecendo seu tempo e habilidades para ajudar sua comunidade.',
      donate_desc: 'Apoie nossa missão e ajude-nos a expandir serviços para toda a Jamaica.',
      offers_opportunities: 'Ofertas e Oportunidades',
      offers_opportunities_desc: 'Descubra ofertas, recursos e programas adaptados às suas necessidades.',
      island_wide_coverage: 'Cobertura em Toda a Ilha', support_personal: 'Apoio que parece pessoal',
      support_personal_desc: 'Jamaica Care conecta vizinhos com localização em tempo real e comunicação clara.',
      feature_1: 'Perfis de voluntários verificados e respostas rápidas',
      feature_2: 'Pedidos baseados em localização para ajuda oportuna',
      feature_3: 'Rastreamento claro do status de cada pedido',
      feature_4: 'Cobertura nas 14 paróquias',
      explore_requests: 'Explorar Pedidos', watch_learn: 'Assistir e Aprender',
      disability_awareness: 'Conscientização sobre Deficiência na Jamaica',
      disability_awareness_desc: 'Aprenda sobre direitos de deficiência, inclusão e apoio comunitário na Jamaica',
      support_mission: 'Apoie Nossa Missão',
      support_mission_desc: 'Sua doação ajuda a alcançar mais jamaicanos necessitados.',
      join_community: 'Junte-se à comunidade Jamaica Care hoje',
      join_community_desc: 'Juntos podemos construir uma Jamaica mais inclusiva e solidária.',
      join_community_btn: 'Junte-se à Comunidade', go_premium: 'Seja Premium',
      about_title: 'Sobre Jamaica Care', about_subtitle: 'Nossa missão é conectar pessoas com deficiência ao apoio.',
      our_mission: 'Nossa Missão', our_vision: 'Nossa Visão', our_values: 'Nossos Valores',
      mission_text: 'Capacitar jamaicanos com deficiência conectando-os com voluntários e serviços essenciais.',
      vision_text: 'Uma Jamaica onde cada pessoa com deficiência tem acesso igual a oportunidades.',
      our_team: 'Nossa Equipe', our_story: 'Nossa História', contact_us: 'Entre em Contato',
      volunteer_title: 'Seja Voluntário', volunteer_subtitle: 'Sem taxas. Sem assinaturas. Apenas você fazendo a diferença.',
      signup_free: 'Cadastre-se Grátis', how_it_works: 'Como Funciona',
      step_1_title: 'Cadastre-se', step_1_desc: 'Crie sua conta de voluntário gratuita em minutos.',
      step_2_title: 'Seja Verificado', step_2_desc: 'Complete um processo de verificação simples.',
      step_3_title: 'Comece a Ajudar', step_3_desc: 'Navegue pelos pedidos e ofereça sua ajuda.',
      why_volunteer: 'Por que ser Voluntário?', volunteer_benefits: 'Benefícios do Voluntariado',
      benefit_1: 'Faça uma diferença real na sua comunidade', benefit_2: 'Horários flexíveis',
      benefit_3: 'Ganhe medalhas e reconhecimento', benefit_4: 'Conecte-se com pessoas',
      donate_title: 'Apoie Nossa Missão', donate_subtitle: 'Sua doação ajuda a conectar mais jamaicanos.',
      donate_now: 'Doar Agora', monthly_giving: 'Doação Mensal', sponsor_parish: 'Patrocinar Paróquia',
      one_time: 'Uma Vez', monthly: 'Mensal', yearly: 'Anual',
      select_amount: 'Selecionar Valor', custom_amount: 'Valor Personalizado', enter_amount: 'Digite o Valor',
      donor_name: 'Seu Nome', donor_email: 'Seu E-mail', donor_message: 'Mensagem (Opcional)',
      anonymous_donation: 'Fazer doação anônima', donate_with_paypal: 'Doar com PayPal', donate_with_card: 'Doar com Cartão',
      thank_you_donation: 'Obrigado pela sua generosa doação!',
      contact_title: 'Entre em Contato', contact_subtitle: 'Estamos aqui para ajudar. Entre em contato!',
      contact_form_title: 'Envie-nos uma mensagem', your_name: 'Seu Nome', your_email: 'Seu E-mail',
      subject: 'Assunto', message: 'Mensagem', send_message: 'Enviar Mensagem',
      message_sent: 'Mensagem enviada com sucesso!', response_time: 'Respondemos em 1-2 dias úteis.',
      location: 'Localização', support_hours: 'Suporte 24/7',
      login_title: 'Bem-vindo de Volta', login_subtitle: 'Entre na sua conta',
      register_title: 'Criar Conta', register_subtitle: 'Junte-se à comunidade Jamaica Care',
      forgot_password: 'Esqueceu a Senha?', remember_me: 'Lembrar-me',
      dont_have_account: 'Não tem conta?', already_have_account: 'Já tem conta?',
      sign_up_here: 'Cadastre-se aqui', sign_in_here: 'Entre aqui',
      or_continue_with: 'Ou continue com', sign_in_google: 'Entrar com Google',
      account_type: 'Tipo de Conta', i_need_help: 'Preciso de ajuda', i_want_to_volunteer: 'Quero ser voluntário',
      agree_terms: 'Concordo com os Termos de Serviço e Política de Privacidade',
      pricing_title: 'Escolha seu Plano', pricing_subtitle: 'Recursos premium para voluntários dedicados',
      free_plan: 'Grátis', premium_plan: 'Premium', enterprise_plan: 'Empresarial',
      per_month: '/mês', per_year: '/ano', most_popular: 'Mais Popular',
      get_started: 'Começar', current_plan: 'Plano Atual', upgrade: 'Atualizar',
      profile_title: 'Configurações do Perfil', personal_info: 'Informações Pessoais',
      account_settings: 'Configurações da Conta', notification_settings: 'Configurações de Notificação',
      change_password: 'Alterar Senha', update_profile: 'Atualizar Perfil',
      upload_photo: 'Enviar Foto', remove_photo: 'Remover Foto',
      footer_tagline: 'Capacitando comunidades através de conexão e apoio.',
      quick_links: 'Links Rápidos', get_involved: 'Participar', legal: 'Legal',
      terms_of_service: 'Termos de Serviço', privacy_policy: 'Política de Privacidade', disclaimers: 'Isenções',
      all_rights_reserved: 'Todos os direitos reservados',
      dark_mode: 'Modo Escuro', light_mode: 'Modo Claro', language: 'Idioma',
      share: 'Compartilhar', report: 'Denunciar', verified: 'Verificado', unverified: 'Não Verificado',
      online: 'Online', offline: 'Offline', new: 'Novo', featured: 'Destaque',
      read_more: 'Ler Mais', see_all: 'Ver Tudo', learn_more: 'Saiba Mais',
      no_results: 'Nenhum resultado encontrado', try_again: 'Tentar Novamente', error_occurred: 'Ocorreu um erro',
      success: 'Sucesso', error: 'Erro', warning: 'Aviso', info: 'Info',
      
      // Leaderboard
      leaderboard_title: 'Campeões da Comunidade',
      leaderboard_subtitle: 'Celebrando nossos incríveis voluntários que fazem a diferença na Jamaica',
      top_volunteers: 'Melhores Voluntários', parish_rankings: 'Classificação por Paróquia',
      filter_by_parish: 'Filtrar por Paróquia', all_parishes: 'Todas as Paróquias',
      points: 'Pontos', level: 'Nível', rank: 'Posição', requests_completed: 'Pedidos Concluídos'
    },
    
    // ==================== ARABIC (RTL) ====================
    ar: {
      nav_home: 'الرئيسية', nav_about: 'عن الموقع', nav_volunteer: 'متطوع', nav_contact: 'اتصل بنا',
      nav_community: 'المجتمع', nav_leaderboard: 'قائمة المتصدرين', nav_donate: 'تبرع',
      nav_login: 'تسجيل الدخول', nav_register: 'التسجيل', nav_profile: 'الملف الشخصي', nav_logout: 'تسجيل الخروج',
      nav_live_map: 'خريطة مباشرة', nav_pricing: 'الأسعار', nav_corporate: 'الشركات',
      user_dashboard: 'لوحة المستخدم', volunteer_dashboard: 'لوحة المتطوع',
      admin_dashboard: 'لوحة الإدارة', volunteer_offers: 'عروض التطوع الخاصة بي',
      background_check: 'فحص الخلفية', my_requests: 'طلباتي', my_offers: 'عروضي',
      welcome: 'مرحباً بك في جامايكا كير', help_needed: 'مطلوب مساعدة', volunteer: 'متطوع',
      user: 'مستخدم', create_request: 'إنشاء طلب', profile: 'الملف الشخصي', settings: 'الإعدادات',
      logout: 'تسجيل الخروج', login: 'تسجيل الدخول', register: 'التسجيل', email: 'البريد الإلكتروني', password: 'كلمة المرور',
      confirm_password: 'تأكيد كلمة المرور', name: 'الاسم', full_name: 'الاسم الكامل', phone: 'الهاتف',
      submit: 'إرسال', cancel: 'إلغاء', save: 'حفظ', delete: 'حذف', edit: 'تعديل',
      view: 'عرض', search: 'بحث', filter: 'تصفية', loading: 'جاري التحميل...', free: 'مجاني',
      messages: 'الرسائل', calendar: 'التقويم', export: 'تصدير', back: 'رجوع', next: 'التالي',
      previous: 'السابق', close: 'إغلاق', open: 'فتح', yes: 'نعم', no: 'لا', ok: 'موافق',
      status_pending: 'قيد الانتظار', status_accepted: 'مقبول', status_completed: 'مكتمل',
      status_cancelled: 'ملغى', status_rejected: 'مرفوض', status_in_progress: 'قيد التنفيذ',
      hero_title: 'تمكين القدرات، خلق الإمكانيات',
      hero_subtitle: 'ربط ذوي الإعاقة بالدعم والفرص التي يستحقونها في جميع أبرشيات جامايكا الـ14.',
      join_now: 'انضم الآن', request_help: 'طلب المساعدة', become_volunteer: 'كن متطوعاً',
      view_offers: 'عرض العروض', people_helped: 'أشخاص تمت مساعدتهم', active_volunteers: 'متطوعون نشطون',
      parishes_covered: 'أبرشيات مغطاة', made_in_jamaica: 'صنع في جامايكا',
      our_services: 'خدماتنا الأساسية', services_subtitle: 'دعم الجامايكيين بالرعاية والتعاطف والمجتمع',
      request_assistance: 'طلب المساعدة', request_assistance_desc: 'احصل على الدعم الذي تحتاجه بسهولة.',
      volunteer_desc: 'أحدث فرقاً من خلال تقديم وقتك ومهاراتك لمساعدة مجتمعك.',
      donate_desc: 'ادعم مهمتنا وساعدنا في توسيع الخدمات في جميع أنحاء جامايكا.',
      offers_opportunities: 'العروض والفرص', offers_opportunities_desc: 'اكتشف العروض والموارد والبرامج المناسبة لاحتياجاتك.',
      island_wide_coverage: 'تغطية على مستوى الجزيرة', support_personal: 'دعم يشعرك بالاهتمام الشخصي',
      support_personal_desc: 'جامايكا كير يجمع الجيران معاً من خلال الموقع في الوقت الفعلي والتواصل الواضح.',
      feature_1: 'ملفات متطوعين موثقة واستجابات سريعة', feature_2: 'طلبات مع تحديد الموقع للمساعدة السريعة',
      feature_3: 'تتبع واضح لحالة كل طلب', feature_4: 'تغطية في جميع الأبرشيات الـ14',
      explore_requests: 'استكشاف الطلبات', watch_learn: 'شاهد وتعلم',
      disability_awareness: 'الوعي بالإعاقة في جامايكا', disability_awareness_desc: 'تعرف على حقوق ذوي الإعاقة والدعم المجتمعي',
      support_mission: 'ادعم مهمتنا', support_mission_desc: 'تبرعك يساعد في الوصول إلى المزيد من الجامايكيين المحتاجين.',
      join_community: 'انضم إلى مجتمع جامايكا كير اليوم', join_community_desc: 'معاً يمكننا بناء جامايكا أكثر شمولاً ودعماً.',
      join_community_btn: 'انضم للمجتمع', go_premium: 'اذهب للمميز',
      about_title: 'عن جامايكا كير', about_subtitle: 'مهمتنا هي ربط ذوي الإعاقة بالدعم الذي يحتاجونه.',
      our_mission: 'مهمتنا', our_vision: 'رؤيتنا', our_values: 'قيمنا',
      mission_text: 'تمكين الجامايكيين ذوي الإعاقة من خلال ربطهم بمتطوعين وخدمات أساسية.',
      vision_text: 'جامايكا حيث يتمتع كل شخص من ذوي الإعاقة بفرص متساوية.',
      our_team: 'فريقنا', our_story: 'قصتنا', contact_us: 'اتصل بنا',
      volunteer_title: 'كن متطوعاً', volunteer_subtitle: 'بدون رسوم. بدون اشتراكات. فقط أنت تصنع الفرق.',
      signup_free: 'سجل مجاناً', how_it_works: 'كيف يعمل',
      step_1_title: 'سجل', step_1_desc: 'أنشئ حساب المتطوع المجاني في دقائق.',
      step_2_title: 'تحقق', step_2_desc: 'أكمل عملية التحقق البسيطة.',
      step_3_title: 'ابدأ المساعدة', step_3_desc: 'تصفح الطلبات وقدم مساعدتك.',
      why_volunteer: 'لماذا تكون متطوعاً؟', volunteer_benefits: 'فوائد التطوع',
      benefit_1: 'أحدث فرقاً حقيقياً في مجتمعك', benefit_2: 'جدول مرن',
      benefit_3: 'احصل على شارات وتقدير', benefit_4: 'تواصل مع أشخاص متشابهين',
      donate_title: 'ادعم مهمتنا', donate_subtitle: 'تبرعك يساعد في ربط المزيد من الجامايكيين بالدعم.',
      donate_now: 'تبرع الآن', monthly_giving: 'تبرع شهري', sponsor_parish: 'رعاية أبرشية',
      one_time: 'مرة واحدة', monthly: 'شهري', yearly: 'سنوي',
      select_amount: 'اختر المبلغ', custom_amount: 'مبلغ مخصص', enter_amount: 'أدخل المبلغ',
      donor_name: 'اسمك', donor_email: 'بريدك الإلكتروني', donor_message: 'رسالة (اختياري)',
      anonymous_donation: 'جعل هذا التبرع مجهول', donate_with_paypal: 'تبرع عبر PayPal', donate_with_card: 'تبرع بالبطاقة',
      thank_you_donation: 'شكراً لتبرعك الكريم!',
      contact_title: 'اتصل بنا', contact_subtitle: 'نحن هنا للمساعدة. تواصل معنا!',
      contact_form_title: 'أرسل لنا رسالة', your_name: 'اسمك', your_email: 'بريدك الإلكتروني',
      subject: 'الموضوع', message: 'الرسالة', send_message: 'إرسال الرسالة',
      message_sent: 'تم إرسال الرسالة بنجاح!', response_time: 'نرد خلال 1-2 أيام عمل.',
      location: 'الموقع', support_hours: 'دعم 24/7',
      login_title: 'مرحباً بعودتك', login_subtitle: 'سجل دخولك إلى حسابك',
      register_title: 'إنشاء حساب', register_subtitle: 'انضم إلى مجتمع جامايكا كير',
      forgot_password: 'نسيت كلمة المرور؟', remember_me: 'تذكرني',
      dont_have_account: 'ليس لديك حساب؟', already_have_account: 'لديك حساب بالفعل؟',
      sign_up_here: 'سجل هنا', sign_in_here: 'سجل الدخول هنا',
      or_continue_with: 'أو تابع مع', sign_in_google: 'تسجيل الدخول مع Google',
      account_type: 'نوع الحساب', i_need_help: 'أحتاج مساعدة', i_want_to_volunteer: 'أريد أن أكون متطوعاً',
      agree_terms: 'أوافق على شروط الخدمة وسياسة الخصوصية',
      pricing_title: 'اختر خطتك', pricing_subtitle: 'ميزات مميزة للمتطوعين المتفانين',
      free_plan: 'مجاني', premium_plan: 'مميز', enterprise_plan: 'للشركات',
      per_month: '/شهر', per_year: '/سنة', most_popular: 'الأكثر شعبية',
      get_started: 'ابدأ', current_plan: 'الخطة الحالية', upgrade: 'ترقية',
      profile_title: 'إعدادات الملف الشخصي', personal_info: 'المعلومات الشخصية',
      account_settings: 'إعدادات الحساب', notification_settings: 'إعدادات الإشعارات',
      change_password: 'تغيير كلمة المرور', update_profile: 'تحديث الملف الشخصي',
      upload_photo: 'رفع صورة', remove_photo: 'إزالة الصورة',
      footer_tagline: 'تمكين المجتمعات من خلال الربط والدعم لذوي الإعاقة.',
      quick_links: 'روابط سريعة', get_involved: 'شارك معنا', legal: 'قانوني',
      terms_of_service: 'شروط الخدمة', privacy_policy: 'سياسة الخصوصية', disclaimers: 'إخلاء المسؤولية',
      all_rights_reserved: 'جميع الحقوق محفوظة',
      dark_mode: 'الوضع الداكن', light_mode: 'الوضع الفاتح', language: 'اللغة',
      share: 'مشاركة', report: 'إبلاغ', verified: 'موثق', unverified: 'غير موثق',
      online: 'متصل', offline: 'غير متصل', new: 'جديد', featured: 'مميز',
      read_more: 'اقرأ المزيد', see_all: 'عرض الكل', learn_more: 'اعرف المزيد',
      no_results: 'لا توجد نتائج', try_again: 'حاول مرة أخرى', error_occurred: 'حدث خطأ',
      success: 'نجاح', error: 'خطأ', warning: 'تحذير', info: 'معلومات',
      
      // Leaderboard
      leaderboard_title: 'أبطال المجتمع',
      leaderboard_subtitle: 'نحتفل بمتطوعينا الرائعين الذين يحدثون فرقاً في جامايكا',
      top_volunteers: 'أفضل المتطوعين', parish_rankings: 'ترتيب الأبرشيات',
      filter_by_parish: 'تصفية حسب الأبرشية', all_parishes: 'جميع الأبرشيات',
      points: 'نقاط', level: 'مستوى', rank: 'ترتيب', requests_completed: 'الطلبات المكتملة'
    },
    
    // ==================== HINDI ====================
    hi: {
      nav_home: 'होम', nav_about: 'हमारे बारे में', nav_volunteer: 'स्वयंसेवक', nav_contact: 'संपर्क करें',
      nav_community: 'समुदाय', nav_leaderboard: 'लीडरबोर्ड', nav_donate: 'दान करें',
      nav_login: 'लॉगिन', nav_register: 'रजिस्टर', nav_profile: 'प्रोफाइल', nav_logout: 'लॉगआउट',
      nav_live_map: 'लाइव मैप', nav_pricing: 'मूल्य', nav_corporate: 'कॉर्पोरेट',
      user_dashboard: 'यूजर डैशबोर्ड', volunteer_dashboard: 'स्वयंसेवक डैशबोर्ड',
      admin_dashboard: 'एडमिन डैशबोर्ड', volunteer_offers: 'मेरे स्वयंसेवा प्रस्ताव',
      background_check: 'बैकग्राउंड चेक', my_requests: 'मेरे अनुरोध', my_offers: 'मेरे प्रस्ताव',
      welcome: 'जमैका केयर में आपका स्वागत है', help_needed: 'मदद चाहिए', volunteer: 'स्वयंसेवक',
      user: 'यूजर', create_request: 'अनुरोध बनाएं', profile: 'प्रोफाइल', settings: 'सेटिंग्स',
      logout: 'लॉगआउट', login: 'लॉगिन', register: 'रजिस्टर', email: 'ईमेल', password: 'पासवर्ड',
      confirm_password: 'पासवर्ड की पुष्टि करें', name: 'नाम', full_name: 'पूरा नाम', phone: 'फोन',
      submit: 'सबमिट', cancel: 'रद्द करें', save: 'सहेजें', delete: 'हटाएं', edit: 'संपादित करें',
      view: 'देखें', search: 'खोजें', filter: 'फ़िल्टर', loading: 'लोड हो रहा है...', free: 'मुफ्त',
      messages: 'संदेश', calendar: 'कैलेंडर', export: 'निर्यात', back: 'वापस', next: 'अगला',
      previous: 'पिछला', close: 'बंद करें', open: 'खोलें', yes: 'हां', no: 'नहीं', ok: 'ठीक है',
      status_pending: 'लंबित', status_accepted: 'स्वीकृत', status_completed: 'पूर्ण',
      status_cancelled: 'रद्द', status_rejected: 'अस्वीकृत', status_in_progress: 'प्रगति में',
      hero_title: 'क्षमताओं को सशक्त बनाना, संभावनाएं बनाना',
      hero_subtitle: 'जमैका के सभी 14 पैरिशों में विकलांग लोगों को समर्थन और अवसरों से जोड़ना।',
      join_now: 'अभी जुड़ें', request_help: 'मदद का अनुरोध करें', become_volunteer: 'स्वयंसेवक बनें',
      view_offers: 'प्रस्ताव देखें', people_helped: 'लोगों की मदद की', active_volunteers: 'सक्रिय स्वयंसेवक',
      parishes_covered: 'कवर किए गए पैरिश', made_in_jamaica: 'जमैका में बना',
      our_services: 'हमारी मुख्य सेवाएं', services_subtitle: 'देखभाल, करुणा और समुदाय के साथ जमैकावासियों का समर्थन',
      request_assistance: 'सहायता का अनुरोध करें', request_assistance_desc: 'आसानी से आवश्यक समर्थन प्राप्त करें।',
      volunteer_desc: 'अपना समय और कौशल देकर अपने समुदाय में बदलाव लाएं।',
      donate_desc: 'हमारे मिशन का समर्थन करें और सेवाओं को विस्तारित करने में मदद करें।',
      offers_opportunities: 'प्रस्ताव और अवसर', offers_opportunities_desc: 'अपनी जरूरतों के अनुसार प्रस्ताव और कार्यक्रम खोजें।',
      island_wide_coverage: 'पूरे द्वीप में कवरेज', support_personal: 'व्यक्तिगत समर्थन',
      support_personal_desc: 'जमैका केयर पड़ोसियों को रियल-टाइम लोकेशन और स्पष्ट संवाद के साथ जोड़ता है।',
      feature_1: 'सत्यापित स्वयंसेवक प्रोफाइल', feature_2: 'लोकेशन-आधारित अनुरोध',
      feature_3: 'स्पष्ट स्थिति ट्रैकिंग', feature_4: 'सभी 14 पैरिशों में कवरेज',
      explore_requests: 'अनुरोध खोजें', watch_learn: 'देखें और सीखें',
      disability_awareness: 'जमैका में विकलांगता जागरूकता', disability_awareness_desc: 'विकलांगता अधिकारों और समर्थन के बारे में जानें',
      support_mission: 'हमारे मिशन का समर्थन करें', support_mission_desc: 'आपका दान अधिक जमैकावासियों तक पहुंचने में मदद करता है।',
      join_community: 'आज ही जमैका केयर समुदाय से जुड़ें', join_community_desc: 'साथ मिलकर हम एक अधिक समावेशी जमैका बना सकते हैं।',
      join_community_btn: 'समुदाय से जुड़ें', go_premium: 'प्रीमियम बनें',
      about_title: 'जमैका केयर के बारे में', about_subtitle: 'हमारा मिशन विकलांग लोगों को समर्थन से जोड़ना है।',
      our_mission: 'हमारा मिशन', our_vision: 'हमारा विजन', our_values: 'हमारे मूल्य',
      mission_text: 'स्वयंसेवकों और आवश्यक सेवाओं से जोड़कर विकलांग जमैकावासियों को सशक्त बनाना।',
      vision_text: 'एक ऐसा जमैका जहां हर विकलांग व्यक्ति को समान अवसर मिले।',
      our_team: 'हमारी टीम', our_story: 'हमारी कहानी', contact_us: 'संपर्क करें',
      volunteer_title: 'स्वयंसेवक बनें', volunteer_subtitle: 'कोई शुल्क नहीं। बस आप बदलाव ला रहे हैं।',
      signup_free: 'मुफ्त में साइन अप करें', how_it_works: 'यह कैसे काम करता है',
      step_1_title: 'साइन अप करें', step_1_desc: 'मिनटों में अपना मुफ्त खाता बनाएं।',
      step_2_title: 'सत्यापित हों', step_2_desc: 'सरल सत्यापन प्रक्रिया पूरी करें।',
      step_3_title: 'मदद शुरू करें', step_3_desc: 'अनुरोध ब्राउज़ करें और सहायता प्रदान करें।',
      why_volunteer: 'स्वयंसेवक क्यों बनें?', volunteer_benefits: 'स्वयंसेवक लाभ',
      benefit_1: 'अपने समुदाय में वास्तविक बदलाव लाएं', benefit_2: 'लचीला समय',
      benefit_3: 'बैज और मान्यता अर्जित करें', benefit_4: 'समान विचारधारा वाले लोगों से जुड़ें',
      donate_title: 'हमारे मिशन का समर्थन करें', donate_subtitle: 'आपका दान अधिक जमैकावासियों की मदद करता है।',
      donate_now: 'अभी दान करें', monthly_giving: 'मासिक दान', sponsor_parish: 'पैरिश प्रायोजित करें',
      one_time: 'एक बार', monthly: 'मासिक', yearly: 'वार्षिक',
      select_amount: 'राशि चुनें', custom_amount: 'कस्टम राशि', enter_amount: 'राशि दर्ज करें',
      donor_name: 'आपका नाम', donor_email: 'आपका ईमेल', donor_message: 'संदेश (वैकल्पिक)',
      anonymous_donation: 'गुमनाम दान करें', donate_with_paypal: 'PayPal से दान करें', donate_with_card: 'कार्ड से दान करें',
      thank_you_donation: 'आपके उदार दान के लिए धन्यवाद!',
      contact_title: 'संपर्क करें', contact_subtitle: 'हम मदद के लिए यहां हैं।',
      contact_form_title: 'हमें संदेश भेजें', your_name: 'आपका नाम', your_email: 'आपका ईमेल',
      subject: 'विषय', message: 'संदेश', send_message: 'संदेश भेजें',
      message_sent: 'संदेश सफलतापूर्वक भेजा गया!', response_time: 'हम 1-2 कार्य दिवसों में जवाब देते हैं।',
      location: 'स्थान', support_hours: '24/7 सहायता',
      login_title: 'वापस स्वागत है', login_subtitle: 'अपने खाते में लॉगिन करें',
      register_title: 'खाता बनाएं', register_subtitle: 'जमैका केयर समुदाय से जुड़ें',
      forgot_password: 'पासवर्ड भूल गए?', remember_me: 'मुझे याद रखें',
      dont_have_account: 'खाता नहीं है?', already_have_account: 'पहले से खाता है?',
      sign_up_here: 'यहां साइन अप करें', sign_in_here: 'यहां लॉगिन करें',
      or_continue_with: 'या इसके साथ जारी रखें', sign_in_google: 'Google से लॉगिन करें',
      account_type: 'खाता प्रकार', i_need_help: 'मुझे मदद चाहिए', i_want_to_volunteer: 'मैं स्वयंसेवक बनना चाहता हूं',
      agree_terms: 'मैं सेवा की शर्तों और गोपनीयता नीति से सहमत हूं',
      pricing_title: 'अपना प्लान चुनें', pricing_subtitle: 'समर्पित स्वयंसेवकों के लिए प्रीमियम सुविधाएं',
      free_plan: 'मुफ्त', premium_plan: 'प्रीमियम', enterprise_plan: 'एंटरप्राइज',
      per_month: '/महीना', per_year: '/वर्ष', most_popular: 'सबसे लोकप्रिय',
      get_started: 'शुरू करें', current_plan: 'वर्तमान प्लान', upgrade: 'अपग्रेड',
      profile_title: 'प्रोफाइल सेटिंग्स', personal_info: 'व्यक्तिगत जानकारी',
      account_settings: 'खाता सेटिंग्स', notification_settings: 'नोटिफिकेशन सेटिंग्स',
      change_password: 'पासवर्ड बदलें', update_profile: 'प्रोफाइल अपडेट करें',
      upload_photo: 'फोटो अपलोड करें', remove_photo: 'फोटो हटाएं',
      footer_tagline: 'कनेक्शन और समर्थन के माध्यम से समुदायों को सशक्त बनाना।',
      quick_links: 'त्वरित लिंक', get_involved: 'शामिल हों', legal: 'कानूनी',
      terms_of_service: 'सेवा की शर्तें', privacy_policy: 'गोपनीयता नीति', disclaimers: 'अस्वीकरण',
      all_rights_reserved: 'सर्वाधिकार सुरक्षित',
      dark_mode: 'डार्क मोड', light_mode: 'लाइट मोड', language: 'भाषा',
      share: 'शेयर', report: 'रिपोर्ट', verified: 'सत्यापित', unverified: 'असत्यापित',
      online: 'ऑनलाइन', offline: 'ऑफलाइन', new: 'नया', featured: 'विशेष',
      read_more: 'और पढ़ें', see_all: 'सभी देखें', learn_more: 'और जानें',
      no_results: 'कोई परिणाम नहीं मिला', try_again: 'पुनः प्रयास करें', error_occurred: 'एक त्रुटि हुई',
      success: 'सफल', error: 'त्रुटि', warning: 'चेतावनी', info: 'जानकारी',
      
      // Leaderboard
      leaderboard_title: 'समुदाय के चैंपियन',
      leaderboard_subtitle: 'जमैका में बदलाव लाने वाले हमारे अद्भुत स्वयंसेवकों का जश्न',
      top_volunteers: 'शीर्ष स्वयंसेवक', parish_rankings: 'पैरिश रैंकिंग',
      filter_by_parish: 'पैरिश द्वारा फ़िल्टर करें', all_parishes: 'सभी पैरिश',
      points: 'अंक', level: 'स्तर', rank: 'रैंक', requests_completed: 'पूर्ण अनुरोध'
    },
    
    // ==================== JAPANESE ====================
    ja: {
      nav_home: 'ホーム', nav_about: '私たちについて', nav_volunteer: 'ボランティア', nav_contact: 'お問い合わせ',
      nav_community: 'コミュニティ', nav_leaderboard: 'ランキング', nav_donate: '寄付する',
      nav_login: 'ログイン', nav_register: '登録', nav_profile: 'プロフィール', nav_logout: 'ログアウト',
      nav_live_map: 'ライブマップ', nav_pricing: '料金', nav_corporate: '企業',
      user_dashboard: 'ユーザーダッシュボード', volunteer_dashboard: 'ボランティアダッシュボード',
      admin_dashboard: '管理者ダッシュボード', volunteer_offers: '私のボランティアオファー',
      background_check: '身元調査', my_requests: '私のリクエスト', my_offers: '私のオファー',
      welcome: 'ジャマイカケアへようこそ', help_needed: 'ヘルプが必要', volunteer: 'ボランティア',
      user: 'ユーザー', create_request: 'リクエストを作成', profile: 'プロフィール', settings: '設定',
      logout: 'ログアウト', login: 'ログイン', register: '登録', email: 'メール', password: 'パスワード',
      confirm_password: 'パスワードを確認', name: '名前', full_name: 'フルネーム', phone: '電話',
      submit: '送信', cancel: 'キャンセル', save: '保存', delete: '削除', edit: '編集',
      view: '表示', search: '検索', filter: 'フィルター', loading: '読み込み中...', free: '無料',
      messages: 'メッセージ', calendar: 'カレンダー', export: 'エクスポート', back: '戻る', next: '次へ',
      previous: '前へ', close: '閉じる', open: '開く', yes: 'はい', no: 'いいえ', ok: 'OK',
      status_pending: '保留中', status_accepted: '承認済み', status_completed: '完了',
      status_cancelled: 'キャンセル済み', status_rejected: '却下', status_in_progress: '進行中',
      hero_title: '能力を高め、可能性を創造する',
      hero_subtitle: 'ジャマイカの14教区全体で障害のある方々をサポートと機会につなげます。',
      join_now: '今すぐ参加', request_help: 'ヘルプをリクエスト', become_volunteer: 'ボランティアになる',
      view_offers: 'オファーを見る', people_helped: '支援した人数', active_volunteers: 'アクティブなボランティア',
      parishes_covered: 'カバーする教区', made_in_jamaica: 'メイドインジャマイカ',
      our_services: '主要サービス', services_subtitle: 'ケア、思いやり、コミュニティでジャマイカの人々をサポート',
      request_assistance: '支援をリクエスト', request_assistance_desc: '必要なサポートを簡単に受けられます。',
      volunteer_desc: '時間とスキルを提供してコミュニティに変化をもたらしましょう。',
      donate_desc: '私たちのミッションをサポートし、サービスの拡大にご協力ください。',
      offers_opportunities: 'オファーと機会', offers_opportunities_desc: 'あなたのニーズに合ったオファーやプログラムを見つけましょう。',
      island_wide_coverage: '島全体をカバー', support_personal: '個人的なサポート',
      support_personal_desc: 'ジャマイカケアはリアルタイムの位置情報と明確なコミュニケーションで隣人をつなぎます。',
      feature_1: '認証済みボランティアプロフィールと迅速な対応', feature_2: '位置情報に基づくタイムリーなヘルプリクエスト',
      feature_3: '各リクエストの明確なステータス追跡', feature_4: '14教区すべてをカバー',
      explore_requests: 'リクエストを探す', watch_learn: '見て学ぶ',
      disability_awareness: 'ジャマイカの障害者意識', disability_awareness_desc: '障害者の権利とコミュニティサポートについて学ぶ',
      support_mission: '私たちのミッションをサポート', support_mission_desc: 'あなたの寄付がより多くのジャマイカの人々に届きます。',
      join_community: '今日ジャマイカケアコミュニティに参加しましょう', join_community_desc: '一緒により包括的なジャマイカを築きましょう。',
      join_community_btn: 'コミュニティに参加', go_premium: 'プレミアムへ',
      about_title: 'ジャマイカケアについて', about_subtitle: '私たちのミッションは障害のある方々をサポートにつなげることです。',
      our_mission: '私たちのミッション', our_vision: '私たちのビジョン', our_values: '私たちの価値観',
      mission_text: 'ボランティアと必要なサービスにつなげることで障害のあるジャマイカの人々を支援します。',
      vision_text: 'すべての障害者が平等な機会を得られるジャマイカ。',
      our_team: '私たちのチーム', our_story: '私たちのストーリー', contact_us: 'お問い合わせ',
      volunteer_title: 'ボランティアになる', volunteer_subtitle: '費用なし。あなたが変化をもたらすだけ。',
      signup_free: '無料で登録', how_it_works: '仕組み',
      step_1_title: '登録', step_1_desc: '数分で無料アカウントを作成。',
      step_2_title: '認証', step_2_desc: '簡単な認証プロセスを完了。',
      step_3_title: 'ヘルプ開始', step_3_desc: 'リクエストを閲覧して支援を提供。',
      why_volunteer: 'なぜボランティア？', volunteer_benefits: 'ボランティアの特典',
      benefit_1: 'コミュニティで本当の変化を', benefit_2: '柔軟なスケジュール',
      benefit_3: 'バッジと認知を獲得', benefit_4: '同じ志の人とつながる',
      donate_title: '私たちのミッションをサポート', donate_subtitle: 'あなたの寄付がより多くの人を助けます。',
      donate_now: '今すぐ寄付', monthly_giving: '月額寄付', sponsor_parish: '教区のスポンサー',
      one_time: '一回', monthly: '月額', yearly: '年額',
      select_amount: '金額を選択', custom_amount: 'カスタム金額', enter_amount: '金額を入力',
      donor_name: 'お名前', donor_email: 'メールアドレス', donor_message: 'メッセージ（任意）',
      anonymous_donation: '匿名で寄付', donate_with_paypal: 'PayPalで寄付', donate_with_card: 'カードで寄付',
      thank_you_donation: '寛大なご寄付ありがとうございます！',
      contact_title: 'お問い合わせ', contact_subtitle: 'いつでもお気軽にご連絡ください。',
      contact_form_title: 'メッセージを送る', your_name: 'お名前', your_email: 'メールアドレス',
      subject: '件名', message: 'メッセージ', send_message: 'メッセージを送信',
      message_sent: 'メッセージが送信されました！', response_time: '1-2営業日以内に返信いたします。',
      location: '場所', support_hours: '24時間サポート',
      login_title: 'おかえりなさい', login_subtitle: 'アカウントにログイン',
      register_title: 'アカウント作成', register_subtitle: 'ジャマイカケアコミュニティに参加',
      forgot_password: 'パスワードをお忘れですか？', remember_me: 'ログイン情報を保存',
      dont_have_account: 'アカウントをお持ちでないですか？', already_have_account: 'すでにアカウントをお持ちですか？',
      sign_up_here: 'ここで登録', sign_in_here: 'ここでログイン',
      or_continue_with: 'または次で続ける', sign_in_google: 'Googleでログイン',
      account_type: 'アカウントタイプ', i_need_help: 'ヘルプが必要', i_want_to_volunteer: 'ボランティアしたい',
      agree_terms: '利用規約とプライバシーポリシーに同意します',
      pricing_title: 'プランを選択', pricing_subtitle: '熱心なボランティアのためのプレミアム機能',
      free_plan: '無料', premium_plan: 'プレミアム', enterprise_plan: 'エンタープライズ',
      per_month: '/月', per_year: '/年', most_popular: '最も人気',
      get_started: '始める', current_plan: '現在のプラン', upgrade: 'アップグレード',
      profile_title: 'プロフィール設定', personal_info: '個人情報',
      account_settings: 'アカウント設定', notification_settings: '通知設定',
      change_password: 'パスワード変更', update_profile: 'プロフィール更新',
      upload_photo: '写真をアップロード', remove_photo: '写真を削除',
      footer_tagline: 'つながりとサポートを通じてコミュニティを支援します。',
      quick_links: 'クイックリンク', get_involved: '参加する', legal: '法的情報',
      terms_of_service: '利用規約', privacy_policy: 'プライバシーポリシー', disclaimers: '免責事項',
      all_rights_reserved: '全著作権所有',
      dark_mode: 'ダークモード', light_mode: 'ライトモード', language: '言語',
      share: '共有', report: '報告', verified: '認証済み', unverified: '未認証',
      online: 'オンライン', offline: 'オフライン', new: '新着', featured: '注目',
      read_more: '続きを読む', see_all: 'すべて見る', learn_more: '詳細を見る',
      no_results: '結果が見つかりません', try_again: '再試行', error_occurred: 'エラーが発生しました',
      success: '成功', error: 'エラー', warning: '警告', info: '情報',
      
      // Leaderboard
      leaderboard_title: 'コミュニティチャンピオン',
      leaderboard_subtitle: 'ジャマイカで活躍する素晴らしいボランティアを称えます',
      top_volunteers: 'トップボランティア', parish_rankings: '教区ランキング',
      filter_by_parish: '教区でフィルター', all_parishes: 'すべての教区',
      points: 'ポイント', level: 'レベル', rank: 'ランク', requests_completed: '完了したリクエスト'
    }
  };

  constructor() {
    this.loadTranslations(this.currentLang());
  }

  private getStoredLang(): Language {
    // First check if user has a stored preference
    if (typeof localStorage !== 'undefined') {
      const stored = localStorage.getItem('preferred_language');
      if (stored && this.languages.some(l => l.code === stored)) {
        return stored as Language;
      }
    }
    
    // Auto-detect from browser locale
    return this.detectBrowserLanguage();
  }

  private detectBrowserLanguage(): Language {
    if (typeof navigator === 'undefined') {
      return 'en';
    }

    // Get browser languages (ordered by preference)
    const browserLanguages = navigator.languages || [navigator.language];
    
    // Language code mapping (browser locale -> our supported language codes)
    const languageMap: { [key: string]: Language } = {
      // English variants
      'en': 'en', 'en-US': 'en', 'en-GB': 'en', 'en-AU': 'en', 'en-CA': 'en', 'en-NZ': 'en', 'en-JM': 'en',
      // Spanish variants
      'es': 'es', 'es-ES': 'es', 'es-MX': 'es', 'es-AR': 'es', 'es-CO': 'es', 'es-CL': 'es', 'es-PE': 'es',
      // French variants
      'fr': 'fr', 'fr-FR': 'fr', 'fr-CA': 'fr', 'fr-BE': 'fr', 'fr-CH': 'fr',
      // German variants
      'de': 'de', 'de-DE': 'de', 'de-AT': 'de', 'de-CH': 'de',
      // Chinese variants
      'zh': 'zh', 'zh-CN': 'zh', 'zh-TW': 'zh', 'zh-HK': 'zh', 'zh-Hans': 'zh', 'zh-Hant': 'zh',
      // Portuguese variants
      'pt': 'pt', 'pt-BR': 'pt', 'pt-PT': 'pt',
      // Arabic variants
      'ar': 'ar', 'ar-SA': 'ar', 'ar-EG': 'ar', 'ar-AE': 'ar', 'ar-MA': 'ar',
      // Hindi
      'hi': 'hi', 'hi-IN': 'hi',
      // Japanese
      'ja': 'ja', 'ja-JP': 'ja',
      // Jamaican Patois (special case - usually not in browser settings, but support it)
      'jam': 'jm'
    };

    // Check each browser language preference in order
    for (const browserLang of browserLanguages) {
      // Try exact match first
      if (languageMap[browserLang]) {
        return languageMap[browserLang];
      }
      
      // Try base language code (e.g., 'en' from 'en-US')
      const baseLang = browserLang.split('-')[0];
      if (languageMap[baseLang]) {
        return languageMap[baseLang];
      }
    }

    // Default to English if no match found
    return 'en';
  }

  setLanguage(lang: Language): void {
    this.currentLang.set(lang);
    if (typeof localStorage !== 'undefined') {
      localStorage.setItem('preferred_language', lang);
    }
    this.loadTranslations(lang);
    
    // Handle RTL for Arabic
    const langInfo = this.languages.find(l => l.code === lang);
    if (typeof document !== 'undefined') {
      document.documentElement.dir = langInfo?.rtl ? 'rtl' : 'ltr';
      document.documentElement.lang = lang;
    }
  }

  private loadTranslations(lang: Language): void {
    this.isLoading.set(true);
    const translations = this.allTranslations[lang] || this.allTranslations['en'];
    this.translations.set(translations);
    this.isLoading.set(false);
  }

  t(key: string): string {
    const translations = this.translations();
    return translations[key] || this.allTranslations['en'][key] || key;
  }

  getCurrentLanguageInfo(): LanguageInfo | undefined {
    return this.languages.find(l => l.code === this.currentLang());
  }

  isRTL(): boolean {
    const lang = this.languages.find(l => l.code === this.currentLang());
    return lang?.rtl || false;
  }

  get isJamaican(): boolean {
    return this.currentLang() === 'jm';
  }

  /**
   * Check if the current language was auto-detected from browser settings
   * Returns true if no stored preference exists
   */
  isAutoDetected(): boolean {
    if (typeof localStorage !== 'undefined') {
      return !localStorage.getItem('preferred_language');
    }
    return true;
  }

  /**
   * Get the detected browser language (for display purposes)
   */
  getDetectedLanguage(): Language {
    return this.detectBrowserLanguage();
  }
}
