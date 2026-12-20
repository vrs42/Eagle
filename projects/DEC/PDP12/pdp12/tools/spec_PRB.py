SPEC=dict(reg='PRB',rev='C',title='PROCESSOR REG. BITS 2 & 3',page=69,bits=('02','03'),pair='2-3',pair2='2-3',
  m221='H16',m221slots='H16/J16',
  en_pc='RCC EN PC 2-11 H',en_ma=('RCB EN MA 0-4 H','RCB EN MA 0-4 H'),en_mb=('RCB EN MB 2-4 H','RCB EN MB 2-4 H'),
  carry_in='PRC CARRY 04 L',shift_in_right='-PRB ADDER 01 H',shift_in_left='-PRB ADDER 04 H',
  parts=[],extra=[],
  notes=['NOTE Bit 02 shift-right input HB1 is "-PRB ADDER 01 H" and bit 03 shift-left input HL2 is "-PRB ADDER 04 H" (names as printed; PRA and PRC make "PRA ADDER 01 L" and "PRC ADDER 04 L").',
         'NOTE Bit 03 adder carry input HM1 is "PRC CARRY 04 L".'])
