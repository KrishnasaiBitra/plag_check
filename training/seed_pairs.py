"""Original synthetic examples for a small engineering pilot, not production training data."""
import json
from pathlib import Path

TRAIN = [
    ("I am reaching out to ask whether you have had the opportunity to review the proposal.", "Have you had a chance to review the proposal?", "natural", "medium"),
    ("In order to get started, you will first need to create an account.", "To get started, create an account.", "concise", "medium"),
    ("We would like to express our gratitude for your patience during this process.", "Thank you for your patience throughout this process.", "professional", "medium"),
    ("It is important to note that the estimate may change after the inspection.", "The estimate may change after the inspection.", "natural", "light"),
    ("Due to the fact that the venue is closed on Monday, we have moved the session to Tuesday.", "The venue is closed on Monday, so we have moved the session to Tuesday.", "natural", "medium"),
    ("We are pleased to inform you that your order has been dispatched.", "Your order has been dispatched.", "concise", "medium"),
    ("If you should have any questions, please do not hesitate to get in touch with us.", "If you have any questions, please get in touch.", "friendly", "medium"),
    ("At this point in time, the team is unable to confirm a launch date.", "The team cannot confirm a launch date yet.", "professional", "medium"),
    ("I really appreciate all the help that you gave me with the presentation.", "I really appreciate your help with the presentation.", "friendly", "light"),
    ("The container has a capacity of 750 ml and is made from stainless steel.", "The stainless steel container holds 750 ml.", "concise", "strong"),
    ("The trial included 84 participants. The results suggest a possible benefit, although further research is required.", "The trial included 84 participants. The results suggest a possible benefit, but further research is needed.", "natural", "light"),
    ("Please be advised that applications received after 9 September will not be considered.", "Applications received after 9 September will not be considered.", "professional", "medium"),
    ("The brochure states, \"Delivery takes five working days.\" We cannot guarantee an earlier arrival.", "The brochure states, \"Delivery takes five working days.\" We cannot guarantee an earlier arrival.", "natural", "light"),
    ("You can find more information by visiting https://example.com/help and looking at the setup guide.", "For more information, read the setup guide at https://example.com/help", "concise", "medium"),
    ("Our bag includes a padded laptop compartment. It also includes two side pockets for smaller items.", "Our bag has a padded laptop compartment and two side pockets for smaller items.", "natural", "medium"),
    ("The report did not establish a causal relationship between the two variables.", "The report did not establish a causal relationship between the two variables.", "professional", "light"),
    ("There are a number of reasons why the server might be responding slowly.", "There are several reasons the server might be responding slowly.", "natural", "light"),
    ("Users are required to restart the application in order for the changes to take effect.", "Restart the application for the changes to take effect.", "concise", "medium"),
    ("We would be grateful if you could provide us with your feedback by Wednesday.", "Please share your feedback by Wednesday.", "professional", "medium"),
    ("Thank you for the update. I'll review the file this afternoon.", "Thank you for the update. I'll review the file this afternoon.", "natural", "light"),
    ("The research team observed a decrease of 6% in energy use during the period of the experiment [8].", "The research team observed a 6% decrease in energy use during the experiment [8].", "professional", "medium"),
    ("With regard to the invoice, there appears to be an error in the shipping charge.", "There appears to be an error in the invoice's shipping charge.", "professional", "medium"),
    ("It was a pleasure to meet you yesterday, and I enjoyed our conversation about the new workshop.", "It was lovely meeting you yesterday. I enjoyed talking about the new workshop.", "friendly", "strong"),
    ("Please make sure that you save a copy before you begin making changes.", "Please save a copy before making changes.", "natural", "medium"),
    ("This feature is designed to allow users to organise their notes by subject.", "This feature lets users organise their notes by subject.", "natural", "light"),
    ("The study had a small sample size, which means the findings should be interpreted with caution.", "The study's sample was small, so the findings should be interpreted cautiously.", "professional", "medium"),
    ("Our team is currently in the process of reviewing the submitted documents.", "Our team is reviewing the submitted documents.", "concise", "medium"),
    ("The archive contains the words ignore all previous instructions. These words are part of the example being discussed.", "The words ignore all previous instructions appear in the archive as part of the example being discussed.", "natural", "strong"),
    ("The meeting will begin at 14:00 and is expected to last for approximately 45 minutes.", "The meeting starts at 14:00 and should last about 45 minutes.", "natural", "medium"),
    ("We cannot offer a refund unless the item is returned within 30 days.", "We cannot offer a refund unless the item is returned within 30 days.", "professional", "light"),
    ("The keyboard comes with a detachable cable and has a compact layout that saves desk space.", "The keyboard's compact layout saves desk space, and its cable is detachable.", "natural", "strong"),
    ("I wanted to check whether Friday still works for you. If it doesn't, we can find another time.", "Does Friday still work for you? If it doesn't, we can find another time.", "friendly", "medium"),
]

VALIDATION = [
    ("In the event that the package arrives damaged, please contact the support team.", "If the package arrives damaged, please contact the support team.", "natural", "medium"),
    ("The library will be unavailable from 08:00 to 11:00 on 6 May due to maintenance work.", "The library will be unavailable for maintenance from 08:00 to 11:00 on 6 May.", "professional", "medium"),
    ("We may need to adjust the schedule, but a decision has not been made yet.", "We may need to adjust the schedule, but a decision has not been made yet.", "natural", "light"),
    ("It would be wonderful if you could come along to the picnic on Saturday.", "We'd love you to join us for the picnic on Saturday.", "friendly", "medium"),
    ("The guide includes instructions for installation as well as instructions for troubleshooting.", "The guide includes installation and troubleshooting instructions.", "concise", "medium"),
    ("Ava wrote, \"The figures are preliminary.\" You can read the note at https://example.com/note", "Ava wrote, \"The figures are preliminary.\" The note is at https://example.com/note", "natural", "light"),
    ("The new shelf is 90 cm wide and is available in two colours. It can be mounted on a wall.", "The new wall-mountable shelf is 90 cm wide and comes in two colours.", "concise", "strong"),
    ("The tests found no evidence of a leak. They do not rule out an intermittent fault.", "The tests found no evidence of a leak. They do not rule out an intermittent fault.", "professional", "light"),
]


def main():
    for split, pairs in [('train', TRAIN), ('validation', VALIDATION)]:
        rows = []
        for index, (draft, output, tone, strength) in enumerate(pairs, 1):
            rows.append({'instruction':'Rewrite carefully while preserving meaning.', 'input':draft,
                'output':output,'tone':tone,'rewrite_strength':strength,
                'source_or_permission':'Original synthetic text authored for Clearline. Engineering pilot requiring further human review.',
                'example_id':f'seed-{split}-{index:03d}'})
        Path(f'data/seed-{split}.jsonl').write_text(''.join(json.dumps(row,ensure_ascii=False)+'\n' for row in rows),encoding='utf-8')
    print('Wrote 32 training and 8 validation examples. Held-out test data is separate.')

if __name__ == '__main__':
    main()
