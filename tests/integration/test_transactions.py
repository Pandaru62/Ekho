from collections.abc import Callable

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, PendingRollbackError
from sqlalchemy.orm import Session

from ekho.models import Language


def test_rollback_discards_uncommitted_data(
    test_session: Session,
    language_factory: Callable[..., Language],
) -> None:

    language_factory()
    language_factory(code="fr", name="Français")
    
    test_session.rollback()
    
    assert test_session.scalars(select(Language)).all() == []

def test_rollback_preserves_committed_data(
    test_session: Session,
    language_factory: Callable[..., Language],
) -> None:

    greek = language_factory()
    test_session.commit()
    
    language_factory(code="fr", name="Français")
    test_session.rollback()
    
    test_session.expunge_all()

    languages = test_session.scalars(select(Language)).all()

    assert len(languages) == 1
    assert languages[0].code == "el"
    

def test_session_recovers_after_integrity_error(
    test_session: Session,
    language_factory: Callable[..., Language],
) -> None:

    language_factory()
    test_session.commit()
    
    with pytest.raises(IntegrityError):
        language_factory()
        
    
    with pytest.raises(PendingRollbackError):
        test_session.scalars(select(Language)).all()
    
    test_session.rollback()
    
    language_factory(code="fr", name="Français")
    test_session.commit()
    test_session.expunge_all()
    
    languages = test_session.scalars(select(Language)).all()

    assert len(languages) == 2

    assert {language.code for language in languages} == {
        "el",
        "fr",
    }
