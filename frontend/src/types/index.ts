export type UserRole = 'ADMIN' | 'HR_OFFICER' | 'COMMANDER' | 'VIEWER'

export type PersonnelStatus = 'ACTIVE' | 'ON_LEAVE' | 'DETACHED' | 'SICK'

export type PersonnelCategory = 'PERMANENT' | 'CADET'

export type UnitType =
  | 'INSTITUTE' | 'COMMAND' | 'FACULTY' | 'DEPARTMENT'
  | 'COURSE' | 'GROUP' | 'BATTALION'

export type AbsenceType = 'LEAVE' | 'DETACHMENT' | 'SICK_LEAVE' | 'OTHER'

export type EventType =
  | 'HIRED' | 'TRANSFERRED' | 'PROMOTED' | 'DISMISSED' | 'CONTRACT' | 'ABSENCE' | 'NOTE'

export type ContractType =
  | 'CONSCRIPT' | 'CONTRACT_1' | 'CONTRACT_3' | 'OFFICER' | 'INDEFINITE'

export interface User {
  id: number
  username: string
  full_name: string
  role: UserRole
  unit_id: number | null
  active: boolean
  created_at: string
}

export interface AuthResponse {
  access_token: string
  token_type: string
  user_id: number
  full_name: string
  role: UserRole
  unit_id: number | null
  password_expired: boolean
  password_days_left: number
}

export interface Unit {
  id: number
  name: string
  short_name: string | null
  parent_id: number | null
  unit_type: UnitType
  commander_name: string | null
  staff_count: number
  children?: Unit[]
}

export interface UnitStaffing {
  unit_id: number
  unit_name: string
  staff_count: number
  actual_count: number
  percentage: number
  by_status: Record<PersonnelStatus, number>
}

export interface Position {
  id: number
  unit_id: number
  title: string
  rank_min: string
  rank_max: string
  count: number
  is_occupied: boolean
}

export interface Personnel {
  id: number
  last_name: string
  first_name: string
  middle_name: string | null
  rank: string
  unit_id: number | null
  unit_name: string | null
  position_id: number | null
  position_title: string | null
  status: PersonnelStatus
  category: PersonnelCategory
  contract_end: string | null
  clearance_level: string
  clearance_expires: string | null
  vos_code: string | null
  shpk_code: string | null
}

export interface PersonnelDetail extends Personnel {
  birth_date: string | null
  gender: string | null
  tax_number: string | null
  address: string | null
  phone: string | null
  email: string | null
  emergency_contact: string | null
  military_id: string | null
  education: string | null
  graduation_year: number | null
  hire_date: string | null
  dismiss_date: string | null
  contract_type: ContractType | null
  contract_start: string | null
  created_at: string
  updated_at: string
}

export interface PersonnelPage {
  items: Personnel[]
  total: number
  page: number
  size: number
}

export interface Absence {
  id: number
  personnel_id: number
  personnel_name: string | null
  unit_id: number | null
  unit_name: string | null
  type: AbsenceType
  start_date: string
  end_date: string
  reason: string | null
  order_number: string | null
  approved_by: string | null
}

export interface PersonnelEvent {
  id: number
  event_type: EventType
  description: string
  event_date: string
  order_number: string | null
  created_by_name: string | null
  created_at: string
  old_value: string | null
  new_value: string | null
}

export interface DocumentItem {
  id: number
  title: string
  file_size: number
  mime_type: string | null
  uploaded_at: string
}

export interface Contract {
  id: number
  contract_type: ContractType
  start_date: string
  end_date: string | null
  order_number: string | null
  is_current: boolean
}

export interface DashboardStats {
  total_personnel: number
  by_status: Record<PersonnelStatus, number>
  by_rank: Record<string, number>
  staffing_percent: number
  contracts_expiring: number
  clearance_expiring: number
  units_staffing: {
    unit_id: number
    unit_name: string
    unit_type: UnitType
    staff_count: number
    actual_count: number
    percent: number
  }[]
  recent_events: {
    id: number
    event_type: string
    description: string
    event_date: string
    personnel_name: string
  }[]
}

// Діючі військові звання ЗСУ (від нижчого до вищого, після реформи 2020).
export const RANKS = [
  'Рекрут','Солдат','Старший солдат',
  'Молодший сержант','Сержант','Старший сержант','Головний сержант',
  'Штаб-сержант','Майстер-сержант','Старший майстер-сержант','Головний майстер-сержант',
  'Молодший лейтенант','Лейтенант','Старший лейтенант','Капітан',
  'Майор','Підполковник','Полковник',
  'Бригадний генерал','Генерал-майор','Генерал-лейтенант','Генерал',
] as const

export const CLEARANCE_LEVELS = [
  'Немає','Таємно','Цілком таємно','Особливої важливості',
] as const

export const CONTRACT_TYPES: { value: ContractType; label: string }[] = [
  { value: 'CONSCRIPT',  label: 'Строкова служба' },
  { value: 'CONTRACT_1', label: 'Контракт 1 рік' },
  { value: 'CONTRACT_3', label: 'Контракт 3 роки' },
  { value: 'OFFICER',    label: 'Офіцерська служба' },
  { value: 'INDEFINITE', label: 'Безстроковий' },
]

export const ABSENCE_TYPES: { value: AbsenceType; label: string }[] = [
  { value: 'LEAVE',      label: 'Відпустка' },
  { value: 'DETACHMENT', label: 'Відрядження' },
  { value: 'SICK_LEAVE', label: 'Лікарняний' },
  { value: 'OTHER',      label: 'Інше' },
]

export const STATUS_LABELS: Record<PersonnelStatus, string> = {
  ACTIVE:    'В наявності',
  ON_LEAVE:  'У відпустці',
  DETACHED:  'У відрядженні',
  SICK:      'Хворий',
}

export const STATUS_OPTIONS: { value: PersonnelStatus; label: string }[] = [
  { value: 'ACTIVE',   label: 'В наявності' },
  { value: 'ON_LEAVE', label: 'Відпустка' },
  { value: 'DETACHED', label: 'Відрядження' },
  { value: 'SICK',     label: 'Хворий' },
]

export const CATEGORY_LABELS: Record<PersonnelCategory, string> = {
  PERMANENT: 'Постійний склад',
  CADET:     'Курсант',
}

export const UNIT_TYPE_LABELS: Record<UnitType, string> = {
  INSTITUTE:  'Інститут',
  COMMAND:    'Командування',
  FACULTY:    'Факультет',
  DEPARTMENT: 'Кафедра',
  COURSE:     'Курс',
  GROUP:      'Група',
  BATTALION:  'Батальйон',
}

export const ROLE_LABELS: Record<UserRole, string> = {
  ADMIN:      'Адміністратор',
  HR_OFFICER: 'Кадровий офіцер',
  COMMANDER:  'Командир',
  VIEWER:     'Перегляд',
}
