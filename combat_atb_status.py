"""ATB status multipliers and display state (not persistent Speed changes)."""

ATB_STATUS_MULTIPLIERS = {'normal':1.0, 'haste':1.5, 'slow':0.70, 'frozen':0.0}
ATB_STATUS_COLORS = {'haste':'#ef5350', 'slow':'#5da9e9', 'frozen':'#f8fbff'}


def atb_status(statuses):
    if 'frozen' in statuses:return 'frozen'
    haste, slow = 'haste' in statuses, 'slow' in statuses
    if haste and not slow:return 'haste'
    if slow and not haste:return 'slow'
    return 'normal'


def atb_status_multiplier(statuses):
    return ATB_STATUS_MULTIPLIERS[atb_status(statuses)]
